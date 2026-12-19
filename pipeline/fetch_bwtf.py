"""Fetch Surfrider Blue Water Task Force (BWTF) data for the Linda Mar sites.

BWTF publishes its citizen-science water-quality results on a public portal
(bwtf.surfrider.org) whose "download annual data" button hits a public,
unauthenticated export endpoint — one CSV per year, all chapters. This script
calls that same endpoint (the one the website itself uses), one year at a
time, and keeps the Linda Mar / San Pedro Creek rows. No login, no scraping of
rendered HTML; robots.txt carries no restrictions (checked 2026-08-15).

Surfrider's San Mateo County Blue Water Task Force is a member of the Linda Mar
Water Quality Coalition. This is its public data, used gently. Raw CSVs land in
data/bwtf/ (gitignored, not ours to republish); this script is the provenance
record.

HOW OFTEN
Each year's file holds every chapter's results, about 3 MB. A refresh downloads
only the recent years (recent_years below). Earlier years have not changed: no
creek-mouth result before 2026 differed between August and December 2026. So
they are read from data/bwtf/, which the Data refresh workflow keeps between
runs and renews on the first refresh of each month.

Sites returned:
  - "Linda Mar Beach/San Pedro Creek" — the CREEK MOUTH (37.5962,-122.5056;
    same reach as the county SPCM/LM5 station). Sampled Dec 2013 → present.
  - "Linda Mar North" / "Linda Mar South" — surf-zone beach transects,
    2012 → ~2014.
  - "<Site> - LM Water Quality Coalition" — the Coalition's four creek sites
    (Linda Mar Bridge = LMMS, Adobe Sanchez = ADMS, Peralta Bridge = PRLT,
    Creek Mouth = SPCM), 2024-07 → present, entero + E. coli, usually posted
    within days of sampling. export_ledger.py uses these to fill gaps in the
    Coalition's own spreadsheets (found 2026-12-07).
"""

import sqlite3
import time
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "pacifica.db"
RAW = ROOT / "data" / "bwtf"
ENDPOINT = "https://mmvk4falrj.execute-api.us-west-2.amazonaws.com/v1/annual"
FIRST_YEAR = 2011
UA = "pacifica-beach-water/1.0 (+https://github.com/augers-co/pacifica-beach-water)"


def recent_years(today=None):
    """The years whose results can still change: this year, and last year from
    January to March, while its last results are still being added."""
    today = today or pd.Timestamp.now()
    return [today.year - 1, today.year] if today.month <= 3 else [today.year]


def download(year):
    """One year of results, all chapters, as the site's own CSV text."""
    r = requests.get(
        ENDPOINT,
        params={"year": year, "timezone": "America/Los_Angeles",
                "timezoneOffset": 480},
        headers={"User-Agent": UA}, timeout=90,
    )
    r.raise_for_status()
    return r.text


def linda_mar_rows(text, year):
    """The Linda Mar rows of one year's CSV. Until the first result of a new year
    is in, the site answers with a short message instead of a table; that is an
    empty year in January, and an error for any year that should have results."""
    df = pd.read_csv(StringIO(text), dtype=str)
    df.columns = [c.strip() for c in df.columns]
    if "site name" not in df.columns:
        now = pd.Timestamp.now()
        if year == now.year and now.month == 1:
            return pd.DataFrame()
        raise ValueError(f"Surfrider's data for {year} is not a table of results: {text[:80]!r}")
    return df[df["site name"].str.contains("san pedro|linda mar|lm water quality coalition",
                                           case=False, na=False)]


def fetch():
    RAW.mkdir(parents=True, exist_ok=True)
    frames = []
    this_year = pd.Timestamp.now().year
    fresh = set(recent_years())
    for y in range(FIRST_YEAR, this_year + 1):
        cache = RAW / f"{y}.csv"
        # earlier years are stable; recent ones must always be re-pulled or
        # new rows never arrive on a machine that has fetched before
        if cache.exists() and y not in fresh:
            text = cache.read_text()
        else:
            text = download(y)
            cache.write_text(text)
            time.sleep(1.5)  # be gentle on a public endpoint
        try:
            lm = linda_mar_rows(text, y)
        except pd.errors.EmptyDataError:
            continue
        if len(lm):
            frames.append(lm)
        print(f"  {y}: {len(lm)} Linda Mar rows")
    return pd.concat(frames, ignore_index=True)


def main():
    lm = fetch()
    # The portal's formatted date column intermittently emits literal
    # "Invalid Date"; stored collectionTime (UTC) is the durable field.
    cd = pd.to_datetime(lm["collection date"], errors="coerce")
    stored = pd.to_datetime(lm["stored collectionTime"], errors="coerce", utc=True)
    lm["collection_date"] = cd.fillna(
        stored.dt.tz_convert("America/Los_Angeles").dt.tz_localize(None).dt.normalize())
    lm["entero"] = pd.to_numeric(lm["Enterococcus (mpn/100mL)"], errors="coerce")
    lm["ecoli"] = pd.to_numeric(lm["Ecoli (mpn/100mL)"], errors="coerce")
    con = sqlite3.connect(DB)
    lm.to_sql("bwtf_lindamar", con, if_exists="replace", index=False)
    con.close()
    print(f"\nbwtf_lindamar: {len(lm)} rows, "
          f"{lm.collection_date.min().date()} → {lm.collection_date.max().date()}")
    print("sites:", dict(lm["site name"].value_counts()))


if __name__ == "__main__":
    main()
