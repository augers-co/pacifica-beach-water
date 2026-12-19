"""Are there new test results? A light look, before the full refresh.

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
     Asked three times a day; it reads only the list of files.
  2. Have the Linda Mar rows in Surfrider's data changed, for the recent years?
     Asked once a day, in the evening look: each year's file is about 3 MB and
     holds every chapter's results.

WHAT IT KEEPS
pipeline/last_seen.json holds a fingerprint (SHA-256) of each answer, never the
results themselves. It is updated only after a refresh has finished, so a
refresh that fails is tried again at the next look. Surfrider's fingerprint is
then taken from the files the refresh itself downloaded, so a refresh started by
the county's table does not set off a second one in the evening.

If a source cannot be reached, this says so and counts it as "nothing new": the
next look is hours away, and Friday's refresh runs whatever this finds.

Usage:
  python pipeline/check_new.py                    # look and report
  python pipeline/check_new.py --out FILE         # also write what was seen
  python pipeline/check_new.py --no-surfrider     # look at the county's folder only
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


def surfrider(read=fetch_bwtf.download):
    """Every Linda Mar row for the recent years, the Coalition's included."""
    rows = []
    for year in fetch_bwtf.recent_years():
        df = fetch_bwtf.linda_mar_rows(read(year), year)
        cols = ["site name", "stored collectionTime", "Enterococcus (mpn/100mL)", "Ecoli (mpn/100mL)"]
        rows += df[cols].fillna("").astype(str).values.tolist() if len(df) else []
    if not rows:
        raise ValueError("no Linda Mar rows in the recent years")
    return fingerprint(rows), f"{len(rows)} rows"


def downloaded(year):
    """The year's file as the refresh just downloaded it."""
    return (fetch_bwtf.RAW / f"{year}.csv").read_text()


def look(sources):
    seen = {}
    for name, source in sources:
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
    ap.add_argument("--no-surfrider", action="store_true", help="do not look at Surfrider's data this time")
    a = ap.parse_args()
    before = json.loads(SEEN.read_text(encoding="utf-8")) if SEEN.exists() else {}

    if a.save:
        now = json.loads(a.save.read_text(encoding="utf-8"))
        if a.not_county:
            now.pop("county", None)
        try:
            now["surfrider"] = surfrider(read=downloaded)[0]
        except (OSError, ValueError, KeyError) as e:
            print(f"surfrider: the refresh's files could not be read ({type(e).__name__}: {e})")
        SEEN.write_text(json.dumps({**before, **now}, indent=1, sort_keys=True) + "\n", encoding="utf-8")
        return 0

    seen = look([("county", county)] + ([] if a.no_surfrider else [("surfrider", surfrider)]))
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
