"""Tide and sea-level test (candidate version 0.2, third test), and the figure
of this season's sea level above the predicted tide.

The test is set out, before its results, in docs/test-plans/v0.2-tide-sea-level.md.

Reads:
  open-data/rule_v0_1_worked.csv   the frozen 243 tests of version 0.1
  data/pacifica.db                 the county's collection times (pipeline/fetch.py)
Fetches (NOAA CO-OPS, public domain; cached in data/noaa/, which is gitignored):
  San Francisco 9414290: observed hourly water level (verified), recent
  six-minute levels averaged to the hour, and hourly predictions;
  Princeton / Half Moon Bay 9414131: hourly predictions (no observations there).
Writes:
  docs/review/tide_test_results.csv
  docs/charts/sea_level_above_prediction_2026.png

Usage:  python pipeline/tide_sea_level.py [--refetch]
Needs numpy, pandas, requests and matplotlib.
"""
import re
import sqlite3
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
FROZEN = ROOT / "open-data" / "rule_v0_1_worked.csv"
DB = ROOT / "data" / "pacifica.db"
CACHE = ROOT / "data" / "noaa" / "sf_hourly.csv"
OUT_TABLE = ROOT / "docs" / "review" / "tide_test_results.csv"
OUT_FIG = ROOT / "docs" / "charts" / "sea_level_above_prediction_2026.png"

API = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
FIRST_YEAR, END = 2000, pd.Timestamp("2026-12-09")
STANDARD, FAR_OVER = 104.0, 312.0
SEED = 20261209


# ------------------------------------------------------------------ NOAA data
def _get(station, product, begin, end, **kw):
    p = dict(product=product, station=station, begin_date=begin, end_date=end, datum="MLLW",
             units="metric", time_zone="lst_ldt", format="json", application="pacifica_beach_water")
    p.update(kw)
    return requests.get(API, params=p, timeout=60).json()


def _frame(j, col):
    d = pd.DataFrame(j.get("data") or j.get("predictions") or [])
    if d.empty:
        return pd.DataFrame(columns=["t", col])
    d["t"] = pd.to_datetime(d.t)
    d[col] = pd.to_numeric(d.v, errors="coerce")
    return d[["t", col]]


def fetch_sea_level():
    obs, pred_sf, pred_pr = [], [], []
    for yr in range(FIRST_YEAR, END.year + 1):
        b, e = f"{yr}0101", f"{yr}1231"
        obs.append(_frame(_get("9414290", "hourly_height", b, e), "obs"))
        pred_sf.append(_frame(_get("9414290", "predictions", b, e, interval="h"), "pred"))
        pred_pr.append(_frame(_get("9414131", "predictions", b, e, interval="h"), "pred_princeton"))
    obs = pd.concat(obs).drop_duplicates("t")
    last = obs.t.max()
    recent, start = [], (last + pd.Timedelta(hours=1)).normalize()
    while start <= END:                                   # six-minute data, 31 days a request
        stop = min(start + pd.Timedelta(days=30), END)
        recent.append(_frame(_get("9414290", "water_level", start.strftime("%Y%m%d"), stop.strftime("%Y%m%d")), "obs"))
        start = stop + pd.Timedelta(days=1)
    rec = pd.concat(recent).set_index("t").obs.resample("h").mean().dropna().reset_index()
    rec = rec[rec.t > last]
    sl = (pd.concat([obs, rec])
          .merge(pd.concat(pred_sf).drop_duplicates("t"), on="t", how="outer")
          .merge(pd.concat(pred_pr).drop_duplicates("t"), on="t", how="outer")
          .sort_values("t"))
    sl["anom"] = sl.obs - sl.pred
    print(f"NOAA: verified hourly through {last}; {len(rec)} preliminary hours added")
    return sl


def load_sea_level(refetch=False):
    if CACHE.exists() and not refetch:
        return pd.read_csv(CACHE, parse_dates=["t"])
    sl = fetch_sea_level()
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    sl.to_csv(CACHE, index=False)
    return sl


# ------------------------------------------------------------------ candidates
def sampling_hours(con):
    """Latest recorded collection time per sampling day at LM5, in hours;
    missing or 00:00 set to 09:00, as the test plan says."""
    ct = pd.read_sql("SELECT SampleDate, CollectionTime FROM ceden_raw "
                     "WHERE StationName LIKE '%#5%' AND Analyte LIKE '%Enterococcus%'", con)
    ct["date"] = pd.to_datetime(ct.SampleDate).dt.normalize()
    hm = ct.CollectionTime.astype(str).str.extract(r"(\d{1,2}):(\d{2})").astype(float)
    ct["hrs"] = hm[0] + hm[1] / 60
    h = ct.groupby("date").hrs.max()
    missing = h.isna() | (h == 0)
    print(f"sampling days: {len(h)}; time missing or 00:00, set to 09:00: {int(missing.sum())}")
    return h.where(~missing, 9.0)


def high_waters(pp):
    """Predicted high waters: local maxima of the hourly series, refined by a
    parabola through the three hourly points around each."""
    v, t = pp.to_numpy(), pp.index
    i = np.where((v[1:-1] > v[:-2]) & (v[1:-1] >= v[2:]))[0] + 1
    den = v[i - 1] - 2 * v[i] + v[i + 1]
    off = np.where(den != 0, 0.5 * (v[i - 1] - v[i + 1]) / den, 0)
    return t[i] + pd.to_timedelta(off, unit="h")


def candidates(dates, hours, sl):
    H = sl.set_index("t").sort_index()
    hw = high_waters(H.pred_princeton.dropna())
    rows = []
    for day in dates:
        t0 = day + pd.Timedelta(hours=float(hours.get(day, 9.0)))
        w24 = H.loc[t0 - pd.Timedelta(hours=24): t0]
        w48 = H.loc[t0 - pd.Timedelta(hours=48): t0]
        j = np.searchsorted(hw, t0)
        near = [hw[k] for k in (j - 1, j) if 0 <= k < len(hw)]
        h = min(((t0 - c).total_seconds() / 3600 for c in near), key=abs) if near else np.nan
        rows.append({"T1": w24.pred_princeton.max(), "T2": w24.anom.mean(), "T3": w48.obs.max(),
                     "T4": np.cos(2 * np.pi * h / 12.42), "h_from_hw": h})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ scoring
def irls(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(200):
        p = 1 / (1 + np.exp(-X @ b))
        s = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]), X.T @ (y - p))
        b += s
        if np.abs(s).max() < 1e-12:
            break
    return b


def auc(score, y):
    score, y = np.asarray(score), np.asarray(y).astype(bool)
    r = pd.Series(score).rank().to_numpy()
    n1, n0 = y.sum(), (~y).sum()
    return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def held_out(X, y, yr, forward=False):
    p = np.full(len(y), np.nan)
    for t in ((2024, 2025, 2026) if forward else sorted(set(yr))):
        te = yr == t
        tr = (yr < t) if forward else ~te
        p[te] = 1 / (1 + np.exp(-X[te] @ irls(X[tr], y[tr])))
    return p


def score(X, d):
    y = (d.result_mpn > STANDARD).astype(int).to_numpy()
    y3 = (d.result_mpn > FAR_OVER).astype(int).to_numpy()
    yr = d.year.to_numpy()
    ph, pf = held_out(X, y, yr), held_out(X, y, yr, True)
    ok = ~np.isnan(pf)
    return dict(n=len(y), auc_fail=round(auc(ph, y), 3), auc_far=round(auc(ph, y3), 3),
                brier=round(np.mean((ph - y) ** 2), 3), fwd_fail=round(auc(pf[ok], y[ok]), 3),
                fwd_far=round(auc(pf[ok], y3[ok]), 3))


def base(d):
    return np.column_stack([np.ones(len(d)), np.log1p(d.rain3_mm), np.log10(np.maximum(d.ground_idx, 1))])


def run_test(W):
    rng = np.random.default_rng(SEED)
    draws = [rng.integers(0, len(W), len(W)) for _ in range(2000)]
    rows = []
    for name, col in [("v0.1", None), ("T1 highest predicted high water, 24 h", "T1"),
                      ("T2 sea level above prediction, 24 h mean", "T2"),
                      ("T3 highest observed water, 48 h", "T3"), ("T4 tide phase at sampling (cos)", "T4")]:
        d = W if col is None else W.dropna(subset=[col]).reset_index(drop=True)
        r = {"model": name}
        if col is None:
            r.update(score(base(d), d))
            r["b3 (90%)"] = ""
        else:
            X = np.column_stack([base(d), d[col].to_numpy()])
            y = (d.result_mpn > STANDARD).astype(int).to_numpy()
            r.update(score(X, d))
            r["v0.1 on same tests"] = score(base(d), d)["auc_fail"]
            sets = draws if len(d) == len(W) else (rng.integers(0, len(d), len(d)) for _ in range(2000))
            bb = np.array([irls(X[k], y[k])[3] for k in sets])
            r["b3 (90%)"] = f"{irls(X, y)[3]:.2f} ({np.percentile(bb, 5):.2f} to {np.percentile(bb, 95):.2f})"
        rows.append(r)
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ figure
def figure(sl):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.dates as mdates
    import matplotlib.pyplot as plt
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "legend.fontsize": 8,
                         "xtick.labelsize": 7, "ytick.labelsize": 7, "axes.spines.top": False,
                         "axes.spines.right": False, "axes.titlelocation": "left", "legend.frameon": False,
                         "savefig.dpi": 400, "savefig.bbox": "tight"})
    d = sl.dropna(subset=["obs", "pred"]).copy()
    d["day"] = d.t.dt.normalize()
    daily = d.groupby("day").agg(anom=("anom", "mean"), obs_max=("obs", "max"), pred_max=("pred", "max")).reset_index()
    daily["year"], daily["md"] = daily.day.dt.year, daily.day.dt.strftime("%m-%d")
    win = daily[(daily.md >= "06-09") & (daily.md <= END.strftime("%m-%d"))].copy()
    win["x"] = pd.to_datetime(f"{END.year}-" + win.md)
    cur = win[win.year == END.year].sort_values("x")
    env = win[win.year < END.year].groupby("x").anom.quantile([.1, .5, .9]).unstack()
    e15 = win[win.year == 2015].sort_values("x")
    print("mean above prediction, 9 Jun to 9 Dec (m), top years:",
          win.groupby("year").anom.mean().sort_values(ascending=False).head(3).round(3).to_dict())

    # Methods:
    # 1. NOAA verified hourly water levels at San Francisco (9414290), MLLW; preliminary six-minute levels averaged to the hour after the last verified hour.
    # 2. Sea level above prediction = observed minus NOAA's predicted tide for the same hour at the same station, averaged per calendar day.
    # 3. Panel a: 2026 daily values (3-day running mean) beside the 10th-90th percentile band and median of the same calendar days in 2000-2025, and the 2015 El Nino autumn (3-day running mean).
    # 4. Panel b: the highest observed and the highest predicted water level of each day in 2026.
    # 5. Shaded: the king tides of 24-26 Nov; dashed line: Monday 7 Dec.
    fig, (a, b) = plt.subplots(2, 1, figsize=(7.2, 5.2), sharex=True)
    a.fill_between(env.index, env[.1], env[.9], color="0.85", lw=0, label="2000-2025, 10th-90th percentile")
    a.plot(env.index, env[.5], color="0.55", lw=1, label="2000-2025, median")
    a.plot(e15.x, e15.anom.rolling(3, center=True, min_periods=1).mean(), color="#8FA9C9", lw=1, label="2015 (El Niño)")
    a.plot(cur.x, cur.anom.rolling(3, center=True, min_periods=1).mean(), color="#C0392B", lw=1.6, label="2026")
    a.axhline(0, color="0.3", lw=0.6)
    a.set_ylabel("Sea level above\nprediction (m)")
    a.set_title("Since late summer, sea level at San Francisco has run above the predicted tide")
    a.legend(loc="upper left", ncol=2)
    b.plot(cur.x, cur.pred_max, color="0.55", lw=1, label="Predicted daily high")
    b.plot(cur.x, cur.obs_max, color="#C0392B", lw=1.4, label="Observed daily high")
    b.set_ylim(1.3, 2.85)
    b.set_ylabel("Daily highest water,\nm above MLLW")
    b.set_title("King tides in late November came in higher than predicted")
    b.legend(loc="upper left", ncol=2)
    for ax in (a, b):
        ax.axvspan(pd.Timestamp("2026-11-24"), pd.Timestamp("2026-11-27"), color="#F2D7A6", alpha=0.6, lw=0)
        ax.axvline(pd.Timestamp("2026-12-07"), color="0.2", lw=0.8, ls="--")
        ax.margins(x=0.01)
    b.annotate("king tides", (pd.Timestamp("2026-11-25"), 1.3), xytext=(-60, 6), textcoords="offset points", fontsize=7, color="0.25")
    b.annotate("7 Dec", (pd.Timestamp("2026-12-07"), 1.3), xytext=(3, 6), textcoords="offset points", fontsize=7, color="0.25")
    b.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    for ax, letter in ((a, "a"), (b, "b")):
        ax.text(-0.12, 1.04, letter, transform=ax.transAxes, fontsize=10, fontweight="bold", va="bottom")
    fig.tight_layout()
    OUT_FIG.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_FIG)
    plt.close(fig)
    print("wrote", OUT_FIG.relative_to(ROOT))


# ------------------------------------------------------------------ main
def main():
    sl = load_sea_level(refetch="--refetch" in sys.argv[1:])
    con = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    hours = sampling_hours(con)
    W = pd.read_csv(FROZEN, float_precision="round_trip")
    W["date"] = pd.to_datetime(W.date)
    W["year"] = W.date.dt.year
    W = pd.concat([W, candidates(W.date, hours, sl)], axis=1)
    res = run_test(W)
    print(res.to_string(index=False))
    OUT_TABLE.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT_TABLE, index=False)
    print("wrote", OUT_TABLE.relative_to(ROOT))
    figure(sl)


if __name__ == "__main__":
    main()
