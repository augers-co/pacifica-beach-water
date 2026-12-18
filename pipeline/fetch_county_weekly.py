"""Read San Mateo County's weekly beach results tables into the database.

WHERE THE DATA COMES FROM
San Mateo County Environmental Health posts a results table each week, as a
PDF, about two days after the Monday sampling. The files sit in a public
Google Drive folder ("Beach Monitoring Documents") that every pin on the
county's Beach Data Map links to:
https://drive.google.com/drive/folders/171NAXgey8FhasyTF34tdYJafFUIFNhK-
Each table gives, for every site sampled that week, E. coli and enterococcus
(MPN per 100 mL) and the 30-day geometric means where the county reports them.
Highlighted (yellow) cells are the values that put a site on the posted list.

These are the same county tests that reach the state's database (CEDEN) weeks
later. This script lets the project use them within days. Where both exist,
the state's copy is the record; `check_against_state()` compares the two.

Checked on 9 Dec 2026 against the state's copy for the 27 sampling days both
held (1 Apr to 19 Oct 2026): #5's E. coli and enterococcus were identical on
26. The exception, the file for 31 May to 6 Jun, carries the state's numbers
for 26 May under the date 1 Jun; the real 1 Jun numbers were never posted to
the folder. One later file (22 to 28 Nov) still says "Sample Date: 11/16" but
holds new numbers; such a date is moved into the file's own week and the row's
`date_note` says so. So a number from these files is provisional until the
state's copy has the same day.

WHAT IT DOES
1. Lists the public folder through Drive's public folder view (no key) and
   downloads any PDF not already in data/county_weekly/ (gitignored).
2. Reads each table with pdfplumber. It stops with an error, and writes
   nothing, if a table is not laid out as expected: it never guesses.
3. Replaces table `county_weekly` in data/pacifica.db: one row per site and
   sampling day.

Usage:  python pipeline/fetch_county_weekly.py [--offline] [--check]
  --offline  read only the PDFs already downloaded
  --check    also compare #5 enterococcus with the state's copy
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pdfplumber
import requests

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "pacifica.db"
CACHE = ROOT / "data" / "county_weekly"
ROOT_FOLDER = "171NAXgey8FhasyTF34tdYJafFUIFNhK-"
UA = {"User-Agent": "pacifica-beach-water/1.0 (+https://github.com/augers-co/pacifica-beach-water)"}
ENTRY = re.compile(
    r'<a href="https://drive\.google\.com/(drive/folders|file/d)/([^/"?]+)[^"]*"[^>]*>.*?'
    r'<div class="flip-entry-title">([^<]*)</div>.*?<div class="flip-entry-last-modified"><div>([^<]*)</div>',
    re.S)
YELLOW = (1.0, 1.0, 0.0)
COLS = ["ecoli", "ecoli_gm", "ent", "ent_gm"]


class LayoutError(Exception):
    """A table that does not look like the county's usual layout."""


# ------------------------------------------------------------------ fetching
def list_folder(folder_id):
    r = requests.get(f"https://drive.google.com/embeddedfolderview?id={folder_id}", headers=UA, timeout=30)
    r.raise_for_status()
    return [(k, i, t.strip(), m.strip()) for k, i, t, m in ENTRY.findall(r.text)]


def list_files():
    """Every PDF in the folder tree, without downloading any."""
    files, stack = [], [(ROOT_FOLDER, "")]
    while stack:
        fid, path = stack.pop()
        for kind, iid, title, modified in list_folder(fid):
            if kind == "drive/folders":
                stack.append((iid, f"{path}/{title}"))
            elif title.lower().endswith(".pdf"):
                files.append({"id": iid, "title": title, "folder": path, "modified": modified})
    if not files:
        raise LayoutError("the county's folder listed no PDF files")
    return files


def fetch():
    """Download every PDF in the folder tree not already cached. Returns the index."""
    CACHE.mkdir(parents=True, exist_ok=True)
    files = list_files()
    for f in files:
        p = CACHE / f"{f['id']}.pdf"
        if p.exists():
            continue
        r = requests.get(f"https://drive.google.com/uc?export=download&id={f['id']}", headers=UA, timeout=60)
        if not (r.ok and r.content[:4] == b"%PDF"):
            raise LayoutError(f"download of {f['title']} did not return a PDF (HTTP {r.status_code})")
        p.write_bytes(r.content)
    (CACHE / "index.json").write_text(json.dumps(files, indent=1))
    return files


# ------------------------------------------------------------------ reading
def _value(cell):
    """A count, or None for blank / not sampled. Keeps '<' and '>' as qualifiers."""
    s = (cell or "").strip().replace(",", "")
    if s in ("", "-", "N/A"):
        return None, ""
    if s.upper().startswith("NS"):          # "NS", "NS/Maintained": not sampled
        return None, "NS"
    if not re.search(r"\d", s):             # a written note, e.g. "*POSTING MAINTAINED ..."
        return None, "note: " + " ".join(s.split())
    q = s[0] if s[0] in "<>" else ""
    s = s.lstrip("<>").strip()
    try:
        return float(s), q
    except ValueError:
        raise LayoutError(f"unreadable value {cell!r}")


def _is_yellow(rect):
    c = rect.get("non_stroking_color")
    return isinstance(c, (tuple, list)) and len(c) == 3 and all(abs(a - b) < 0.05 for a, b in zip(c, YELLOW))


def _week_from_title(title, near):
    """The week a file's name gives, e.g. 'Beach Data for 11.22.26 to 11.28.2026.pdf'.
    Not every name has a year, so it is the year that puts the week closest to the
    table's own date: a December date left over in a January file stays a week off,
    not a year."""
    m = re.search(r"(\d{1,2})\.(\d{1,2})(?:\.\d{2,4})?\s*to\s*(\d{1,2})\.(\d{1,2})", title)
    if not m:
        return None
    a = min((pd.Timestamp(y, int(m.group(1)), int(m.group(2))) for y in (near.year - 1, near.year, near.year + 1)),
            key=lambda t: abs(t - near))
    b = pd.Timestamp(a.year + (int(m.group(3)) < int(m.group(1))), int(m.group(3)), int(m.group(4)))
    return a, b


def _columns(header):
    """Column positions from a section's threshold row. The county's tables
    sometimes carry an empty column after the site name, so positions are read,
    not assumed."""
    ss = [i for i, c in enumerate(header) if c and "Single Sample" in c]
    gm = [i for i, c in enumerate(header) if c and "Geometric" in c]
    if not ss:
        raise LayoutError(f"no 'Single Sample' column in header {header!r}")
    ec, en = ss[0], (ss[1] if len(ss) > 1 else None)
    return {"ecoli": ec,
            "ecoli_gm": next((g for g in gm if g > ec and (en is None or g < en)), None),
            "ent": en,
            "ent_gm": next((g for g in gm if en is not None and g > en), None)}


def read_table(path, title=""):
    """Rows of one weekly file: sample date, site, section, four values with
    qualifiers, and which cells were highlighted as posted."""
    with pdfplumber.open(path) as pdf:
        rows = []
        for page in pdf.pages:
            yellow = [r for r in page.rects if _is_yellow(r)]
            for table in page.find_tables():
                data = table.extract()
                date = None
                for cells in data:
                    m = re.search(r"Sample Date:\s*(\d{1,2}/\d{1,2}/\d{2,4})", " ".join(c or "" for c in cells))
                    if m:
                        date = pd.to_datetime(m.group(1)).normalize()
                if date is None:
                    # From 14 Dec 2026 the page also has a small box of notes ("Highlighted
                    # cells are posted this week."). A box with no results header is
                    # skipped; one with a header but no date is still an error.
                    if not any("Single Sample" in (c or "") for cells in data for c in cells):
                        continue
                    raise LayoutError(f"{path.name}: no 'Sample Date' in the table")
                # A table's own date is sometimes left over from the week before. When it
                # falls outside the week the file is named for, the same weekday inside
                # that week is used instead, and the row says so.
                date_note = ""
                week = _week_from_title(title, date)
                if week and not (week[0] <= date <= week[1]):
                    fixed = week[0] + pd.Timedelta(days=(date.weekday() - week[0].weekday()) % 7)
                    date_note = f"table said {date.date()}; file is for {week[0].date()} to {week[1].date()}"
                    date = fixed
                section, cols = None, None
                for r_i, cells in enumerate(data):
                    label = (cells[0] or "").strip()
                    if any("Single Sample" in (c or "") for c in cells[1:]):
                        cols = _columns(cells)
                        if label:
                            section = label.split("\n")[0]
                        continue
                    if not label or label.startswith(("Beach/Creek", "Sample Date")):
                        continue
                    if re.match(r"(Beaches|Creeks|Bay Sites)\b", label):
                        section = label.split("\n")[0]
                        continue
                    if cols is None:
                        raise LayoutError(f"{path.name}: site row {label!r} before any header")
                    row = {"sample_date": date, "date_note": date_note, "site": " ".join(label.split()), "section": section}
                    bbox_row = table.rows[r_i]
                    for col in COLS:
                        i = cols[col]
                        v, q = _value(cells[i] if i is not None and i < len(cells) else None)
                        row[col], row[col + "_qual"] = v, q
                        cb = bbox_row.cells[i] if i is not None and i < len(bbox_row.cells) else None
                        row[col + "_posted"] = bool(cb and any(
                            y["x0"] <= (cb[0] + cb[2]) / 2 <= y["x1"] and y["top"] <= (cb[1] + cb[3]) / 2 <= y["bottom"]
                            for y in yellow))
                    rows.append(row)
    if not rows:
        raise LayoutError(f"{path.name}: no site rows read")
    if not any("Linda Mar #5" in r["site"] for r in rows):
        raise LayoutError(f"{path.name}: Linda Mar #5 not found")
    return rows


def read_all(files):
    out = []
    for f in files:
        for r in read_table(CACHE / f"{f['id']}.pdf", f["title"]):
            r.update(file_id=f["id"], file_title=f["title"], file_modified=f["modified"])
            out.append(r)
    df = pd.DataFrame(out)
    # The same week's file sits in two month folders: keep one copy per site and day.
    df = df.sort_values(["sample_date", "site", "file_id"]).drop_duplicates(["sample_date", "site"], keep="last")
    df["posted"] = df[[c + "_posted" for c in COLS]].any(axis=1)
    return df.reset_index(drop=True)


# ------------------------------------------------------------------ checking
def check_against_state(df, con):
    """Compare #5 enterococcus with the state's copy where both have the day."""
    c = pd.read_sql("SELECT SampleDate, Result FROM ceden_raw "
                    "WHERE StationName LIKE '%#5%' AND Analyte LIKE '%Enterococcus%'", con)
    c["sample_date"] = pd.to_datetime(c.SampleDate).dt.tz_localize(None).dt.normalize()
    c = c.assign(state=pd.to_numeric(c.Result, errors="coerce")).groupby("sample_date").state.max()
    m = df[df.site.str.startswith("Linda Mar #5")].set_index("sample_date").ent.to_frame("county_file").join(c, how="inner").dropna()
    same = int((m.county_file == m.state).sum())
    print(f"#5 enterococcus, days in both: {len(m)}; identical: {same}; "
          f"pass/fail agree: {int(((m.county_file > 104) == (m.state > 104)).sum())}")
    for d, r in m[m.county_file != m.state].iterrows():
        print(f"   differs {d.date()}: county file {r.county_file:g}, state {r.state:g}")
    return m


# ------------------------------------------------------------------ main
def main():
    args = sys.argv[1:]
    if "--offline" in args:
        files = json.loads((CACHE / "index.json").read_text())
    else:
        files = fetch()
    df = read_all(files)
    con = sqlite3.connect(DB)
    df.assign(sample_date=df.sample_date.dt.strftime("%Y-%m-%d")).to_sql("county_weekly", con, if_exists="replace", index=False)
    lm = df[df.site.str.startswith("Linda Mar")]
    print(f"county_weekly: {len(df)} rows, {df.sample_date.nunique()} sampling days, "
          f"{df.sample_date.min().date()} to {df.sample_date.max().date()}; Linda Mar rows: {len(lm)}")
    if "--check" in args:
        check_against_state(df, con)
    con.close()


if __name__ == "__main__":
    main()
