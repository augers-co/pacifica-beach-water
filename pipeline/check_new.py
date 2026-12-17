"""Are there new test results? A light look, several times a day, before the full refresh.

WHY
The full refresh rebuilds the database from every source and takes about five
minutes. New results arrive about once or twice a week and not on a fixed day:
  the county's table   usually on the Wednesday after Monday's sampling,
                       sometimes Thursday or later
  Surfrider            about two days after each test, on any day
  the Coalition        its Monday results appear in Surfrider's data, often
                       several weeks of them at once
So this script asks two questions, and the full refresh runs only if the answer
to either is yes:
  1. Does the county's public folder hold a file it did not hold before?
  2. Have the Linda Mar rows in Surfrider's data changed, for this year or last?

WHAT IT KEEPS
pipeline/last_seen.json holds a fingerprint (SHA-256) of each answer, never the
results themselves. It is updated only after a refresh has finished, so a
refresh that fails is tried again at the next look.

If a source cannot be reached, this says so and counts it as "nothing new": the
next look is hours away, and Friday's refresh runs whatever this finds.

Usage:
  python pipeline/check_new.py                    # look and report
  python pipeline/check_new.py --out FILE         # also write what was seen
  python pipeline/check_new.py --full --out FILE  # refresh whatever is found
  python pipeline/check_new.py --save FILE        # after a refresh: remember it
  python pipeline/check_new.py --save FILE --not-county   # the county's tables
                                                  # could not be read this time
In GitHub Actions it also sets the step output `new` to true or false.
"""
import argparse
import hashlib
import json
import os
import sys
from datetime import date
from pathlib import Path

import requests

import fetch_bwtf
import fetch_county_weekly

SEEN = Path(__file__).resolve().parent / "last_seen.json"


def fingerprint(rows):
    return hashlib.sha256(json.dumps(sorted(rows), ensure_ascii=False).encode("utf-8")).hexdigest()


def county():
    """The county's files by id and name. Not their "last modified" text: the
    folder shows a time on the first day and a date after that."""
    files = fetch_county_weekly.list_files()
    return fingerprint([f["id"], f["title"]] for f in files), f"{len(files)} files"


def surfrider():
    """Every Linda Mar row for this year and last, the Coalition's included."""
    rows = []
    for year in (date.today().year - 1, date.today().year):
        df = fetch_bwtf.linda_mar_rows(fetch_bwtf.download(year), year)
        cols = ["site name", "stored collectionTime", "Enterococcus (mpn/100mL)", "Ecoli (mpn/100mL)"]
        rows += df[cols].fillna("").astype(str).values.tolist() if len(df) else []
    if not rows:
        raise ValueError("no Linda Mar rows in two years of data")
    return fingerprint(rows), f"{len(rows)} rows"


def look():
    seen = {}
    for name, source in (("county", county), ("surfrider", surfrider)):
        try:
            seen[name], what = source()
            print(f"{name}: {what}")
        except (requests.RequestException, fetch_county_weekly.LayoutError, ValueError, KeyError) as e:
            print(f"{name}: could not be read this time ({type(e).__name__}: {e})")
    return seen


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--full", action="store_true", help="answer yes whatever is found")
    ap.add_argument("--out", type=Path, help="write what was seen to this file")
    ap.add_argument("--save", type=Path, help="remember what this file says was seen, then stop")
    ap.add_argument("--not-county", action="store_true", help="with --save: leave the county's entry as it was")
    a = ap.parse_args()
    before = json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else {}

    if a.save:
        now = json.loads(a.save.read_text(encoding="utf-8"))
        if a.not_county:
            now.pop("county", None)
        SEEN.write_text(json.dumps({**before, **now}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return 0

    seen = look()
    changed = [name for name, mark in seen.items() if before.get(name) != mark]
    new = a.full or bool(changed)
    print("new since the last refresh: " + (", ".join(changed) or "nothing")
          + (" (full refresh asked for)" if a.full else ""))
    if a.out:
        a.out.write_text(json.dumps(seen), encoding="utf-8")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"new={'true' if new else 'false'}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
