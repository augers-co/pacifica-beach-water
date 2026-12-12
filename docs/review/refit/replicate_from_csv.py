#!/usr/bin/env python3
"""Rebuild the table of 448 tests and refit the model without the project's database.

Needs numpy and pandas only.

    python3 replicate_from_csv.py --surfrider /path/to/your_download.csv

--surfrider   The file you download yourself from Surfrider's Blue Water Task Force site
              (https://bwtf.surfrider.org/): San Mateo County chapter, site
              "Linda Mar Beach/San Pedro Creek", "Download Data", CSV. This project does
              not redistribute Surfrider's results.
--county      The county's rows (default: pooled_tests_county_rows.csv beside this script).
--rain        Daily rain and ground index (default: rain_and_ground_through_2026-12-07.csv).

Prints the counts, the weights and the ranking score. A correct rebuild gives:
448 tests (243 county, 205 Surfrider); 289 failed (150 and 139); weights 2.066, 0.628,
-1.239; ranking score with each year hidden in turn 0.709.
"""
import argparse, pathlib
import numpy as np, pandas as pd

HERE = pathlib.Path(__file__).resolve().parent
ap = argparse.ArgumentParser()
ap.add_argument("--surfrider", required=True)
ap.add_argument("--county", default=HERE / "pooled_tests_county_rows.csv")
ap.add_argument("--rain", default=HERE / "rain_and_ground_through_2026-12-07.csv")
a = ap.parse_args()

rain = pd.read_csv(a.rain, parse_dates=["date"]).set_index("date")
p = rain["rain_mm"]
rain3 = p + p.shift(1) + p.shift(2)          # the test day and the two days before
ground = rain["ground_index_through_day_before"]

county = pd.read_csv(a.county, parse_dates=["date"])[["date", "result"]].assign(group="county")

s = pd.read_csv(a.surfrider)
s = s[s["site name"] == "Linda Mar Beach/San Pedro Creek"].copy()
cd = pd.to_datetime(s["collection date"], errors="coerce")
if "stored collectionTime" in s.columns:   # the download sometimes reads "Invalid Date" here
    st = pd.to_datetime(s["stored collectionTime"], errors="coerce", utc=True)
    cd = cd.fillna(st.dt.tz_convert("America/Los_Angeles").dt.tz_localize(None))
s["date"] = cd.dt.normalize()
s["result"] = pd.to_numeric(s["Enterococcus (mpn/100mL)"], errors="coerce")
s = s.dropna(subset=["result"])
s = s[(s.date >= "2022-01-03") & (s.date <= "2026-10-19")]
s = s.groupby("date", as_index=False, sort=False).first()   # one result a day: the first listed
s = s[["date", "result"]].assign(group="surfrider")

t = pd.concat([county, s]).sort_values(["date", "group"]).reset_index(drop=True)
t["rain3"] = rain3.reindex(t.date).values
t["ground"] = ground.reindex(t.date).values
t["failed"] = (t.result > 104).astype(int)
t["far_over"] = (t.result > 312).astype(int)

X = np.column_stack([np.ones(len(t)), np.log1p(t.rain3), np.log10(np.maximum(t.ground, 1))])
y = t.failed.values.astype(float)

def fit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(50):                        # Newton's method
        pr = 1 / (1 + np.exp(-X @ b))
        step = np.linalg.solve(X.T @ (X * (pr * (1 - pr))[:, None]), X.T @ (y - pr))
        b += step
        if np.abs(step).max() < 1e-10:
            break
    return b

def ranking_score(score, y):
    r = pd.Series(score).rank().values
    n1, n0 = y.sum(), (1 - y).sum()
    return (r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)

w = fit(X, y)
yr = t.date.dt.year.values
hidden = np.zeros(len(t))
for k in range(2022, 2027):
    m = yr == k
    hidden[m] = X[m] @ fit(X[~m], y[~m])

g = t.groupby("group")
print("tests:", len(t), {k: int(v) for k, v in g.size().items()})
print("failed:", int(t.failed.sum()), {k: int(v) for k, v in g.failed.sum().items()}, "| far over:", int(t.far_over.sum()))
print("weights:", np.round(w, 3))
print("ranking score, each year hidden in turn: %.3f (far over %.3f)" % (ranking_score(hidden, y), ranking_score(hidden, t.far_over.values.astype(float))))
