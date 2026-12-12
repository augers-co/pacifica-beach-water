#!/usr/bin/env python3
"""Stand-alone pooled model for the Linda Mar creek-mouth forecast (Part A of the refit plan).

Uses numpy, pandas, scipy and the standard library only. It does not import, and never
modifies, pipeline/forecast_rule.py or any other live-forecast code.

    python3 -I pooled_model.py --db /path/to/pacifica.db --out /path/to/outdir

What it does
  1. Builds the table of creek-mouth enterococcus tests from the database alone:
       county   ceden_raw, StationCode 'Linda Mar Beach #5', Analyte 'Enterococcus'
       Surfrider bwtf_lindamar, site name 'Linda Mar Beach/San Pedro Creek'
     3 January 2022 to 19 October 2026, one result per group per day (the first row in
     database order where a day has two: only Surfrider, 20 October 2022, 134 over 52).
     Rain over three days = weather_daily.precip_mm on the test day and the two days before.
     Ground index = rain_context.ground_idx on the test day (through the day before); it is
     checked against an index rebuilt from weather_daily with rates 0.90 and 0.97.
  2. Fits  z = a + b ln(1 + rain3) + c log10(max(ground, 1))  by unpenalised maximum
     likelihood (Newton / IRLS).
  3. Cross-validates (each calendar year 2022..2026 hidden in turn, fitted on the other four,
     the five sets of predictions pooled) and forward in time (2024, 2025, 2026 each from the
     earlier years only).
  4. 90% ranges: 2,000 bootstrap re-draws within group (county, Surfrider), percentiles 5, 95.
Writes in --out: pooled_tests.csv, weights.csv, scores.csv, levels.csv.
"""
import argparse
import os
import sqlite3

import numpy as np
import pandas as pd
from scipy.stats import rankdata

STANDARD = 104.0
FAR = 312.0
START, END = "2022-01-03", "2026-10-19"
YEARS = (2022, 2023, 2024, 2025, 2026)
FORWARD = (2024, 2025, 2026)
CUTS = (0.5, 0.7, 0.85)
LEVEL_NAMES = ["About 4 in 10", "About 6 in 10", "About 8 in 10", "About 9 in 10"]
SEED = 20261211
N_DRAWS = 2000


# ---------------------------------------------------------------- building the table
def creek_mouth_results(con):
    """Every creek-mouth enterococcus result, one per group per day (first row in database order)."""
    b = pd.read_sql(
        "select rowid rid, collection_date d, entero r from bwtf_lindamar "
        "where \"site name\"='Linda Mar Beach/San Pedro Creek' and entero is not null", con)
    b["d"] = pd.to_datetime(b.d).dt.normalize(); b["group"] = "surfrider"
    c = pd.read_sql(
        "select rowid rid, SampleDate d, Result r from ceden_raw "
        "where StationCode='Linda Mar Beach #5' and Analyte='Enterococcus' and Result is not null", con)
    c["d"] = pd.to_datetime(c.d.astype(str).str[:10]); c["group"] = "county"
    a = pd.concat([b, c]).sort_values(["d", "rid"])
    return a.groupby(["d", "group"], as_index=False).first()[["d", "group", "r"]].rename(
        columns={"d": "date", "r": "result"})


def rebuild_ground(precip, fast=0.90, slow=0.97):
    """Index as in pipeline/features.py (rewritten here):
       F_t = fast F_{t-1} + 0.5 P_t + 0.5 P_{t-1};  G_t = slow G_{t-1} + 0.10 F_{t-1}."""
    P = precip.fillna(0).to_numpy(float)
    F = np.zeros(len(P)); G = np.zeros(len(P))
    for i in range(1, len(P)):
        F[i] = fast * F[i - 1] + 0.5 * P[i] + 0.5 * P[i - 1]
        G[i] = slow * G[i - 1] + 0.10 * F[i - 1]
    return pd.Series(G, index=precip.index)


def load_weather(con):
    w = pd.read_sql("select date, precip_mm from weather_daily", con)
    w["date"] = pd.to_datetime(w.date)
    precip = w.set_index("date").precip_mm.sort_index()
    rc = pd.read_sql("select date, ground_idx from rain_context", con)
    rc["date"] = pd.to_datetime(rc.date)
    return precip, rc.set_index("date").ground_idx.sort_index()


def rain_window(precip, dates, days=3):
    p = precip.fillna(0)
    return sum(p.reindex(dates - pd.Timedelta(days=k)).to_numpy() for k in range(days))


def recent_result(tests_all, dates, lo, hi):
    """Most recent result (either group) sampled lo..hi days before each date; the larger if two
    groups share that day. Returns (result, age in days)."""
    out_r, out_a = [], []
    for d in dates:
        w = tests_all[(tests_all.date >= d - pd.Timedelta(days=hi)) & (tests_all.date <= d - pd.Timedelta(days=lo))]
        if not len(w):
            out_r.append(np.nan); out_a.append(np.nan); continue
        last = w[w.date == w.date.max()]
        out_r.append(last.result.max()); out_a.append((d - w.date.max()).days)
    return np.array(out_r), np.array(out_a)


def build_tests(con):
    allres = creek_mouth_results(con)
    precip, rc_ground = load_weather(con)
    t = allres[(allres.date >= START) & (allres.date <= END)].sort_values(["group", "date"]).reset_index(drop=True)  # county rows first, as in the earlier table
    t["failed"] = (t.result > STANDARD).astype(int)
    t["far_over"] = (t.result > FAR).astype(int)
    t["rain3"] = rain_window(precip, t.date)
    t["ground"] = rc_ground.reindex(t.date).to_numpy()
    rebuilt = rebuild_ground(precip).reindex(t.date).to_numpy()
    t.attrs["ground_rebuild_max_abs_diff"] = float(np.nanmax(np.abs(rebuilt - t.ground.to_numpy())))
    t["year"] = t.date.dt.year
    t["last_result_2to14d"], t["last_result_age_days"] = recent_result(allres, t.date, 2, 14)
    t["last_result_1to14d"], _ = recent_result(allres, t.date, 1, 14)
    prev = []
    for d, g in zip(t.date, t.group):
        x = allres[(allres.group == g) & (allres.date < d)]
        prev.append(x.result.iloc[-1] if len(x) else np.nan)   # allres is sorted by date
    t["last_result_same_group_any_age"] = prev
    return t, allres, precip


# ---------------------------------------------------------------- model
def design(rain3, ground):
    rain3 = np.asarray(rain3, float); ground = np.maximum(np.asarray(ground, float), 1.0)
    return np.column_stack([np.ones(rain3.size), np.log1p(rain3), np.log10(ground)])


def fit_logistic(X, y, iters=100):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(X @ b)))
        step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]), X.T @ (y - p))
        b = b + step
        if np.max(np.abs(step)) < 1e-12:
            break
    return b


def predict(X, b):
    return 1.0 / (1.0 + np.exp(-(X @ b)))


def auc(score, y):
    score = np.asarray(score, float); y = np.asarray(y, bool)
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = rankdata(score)
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def cv_predict(X, y, year, mask=None):
    """Each year hidden in turn, fitted on the others (only on tests where mask is True)."""
    p = np.full(len(y), np.nan)
    m = np.ones(len(y), bool) if mask is None else mask
    for t in sorted(set(year[m])):
        te = m & (year == t); tr = m & (year != t)
        p[te] = predict(X[te], fit_logistic(X[tr], y[tr]))
    return p


def fwd_predict(X, y, year, mask=None):
    """2024, 2025, 2026 each from earlier years only (other tests NaN)."""
    p = np.full(len(y), np.nan)
    m = np.ones(len(y), bool) if mask is None else mask
    for t in FORWARD:
        te = m & (year == t); tr = m & (year < t)
        p[te] = predict(X[te], fit_logistic(X[tr], y[tr]))
    return p


def level_index(p):
    return np.searchsorted(CUTS, np.asarray(p, float), side="right")


def boot_indices(group, n_draws=N_DRAWS, seed=SEED):
    """Re-draws within group (county first, then Surfrider)."""
    rng = np.random.default_rng(seed)
    idx = [np.flatnonzero(group == g) for g in np.unique(group)]
    for _ in range(n_draws):
        yield np.concatenate([rng.choice(a, len(a)) for a in idx])


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    con = sqlite3.connect(f"file:{a.db}?mode=ro", uri=True)
    t, _, _ = build_tests(con)
    con.close()
    y = t.failed.to_numpy(float); y3 = t.far_over.to_numpy(float); yr = t.year.to_numpy(); g = t.group.to_numpy()
    X = design(t.rain3, t.ground)
    b = fit_logistic(X, y)
    p = cv_predict(X, y, yr); pf = fwd_predict(X, y, yr)
    t["hidden_year_chance"] = p; t["forward_chance"] = pf
    t["level"] = [LEVEL_NAMES[i] for i in level_index(p)]
    t.drop(columns=["year"]).to_csv(os.path.join(a.out, "pooled_tests.csv"), index=False)

    bw, ba = [], []
    for i in boot_indices(g):
        bw.append(fit_logistic(X[i], y[i])); ba.append(auc(p[i], y[i]))
    bw = np.array(bw); lo, hi = np.percentile(bw, [5, 95], axis=0); alo, ahi = np.percentile(ba, [5, 95])
    names = ["intercept", "ln(1 + rain3)", "log10(max(ground, 1))"]
    pd.DataFrame({"term": names, "weight": b, "lo5": lo, "hi95": hi}).to_csv(os.path.join(a.out, "weights.csv"), index=False)

    f = ~np.isnan(pf)
    sc = {
        "tests": len(t), "county": int((g == "county").sum()), "surfrider": int((g == "surfrider").sum()),
        "failed": int(y.sum()), "far_over": int(y3.sum()),
        "ground_rebuild_max_abs_diff": t.attrs["ground_rebuild_max_abs_diff"],
        "cv_auc_fail": auc(p, y), "cv_auc_far_over": auc(p, y3),
        "cv_auc_fail_lo5": alo, "cv_auc_fail_hi95": ahi,
        "forward_n": int(f.sum()), "forward_auc_fail": auc(pf[f], y[f]), "forward_auc_far_over": auc(pf[f], y3[f]),
        "cv_brier": float(np.mean((p - y) ** 2)),
    }
    for k in YEARS:
        m = yr == k
        sc[f"cv_auc_fail_{k}"] = auc(p[m], y[m])
    dry = t.rain3.to_numpy() < 1
    sc["cv_auc_fail_dry_rain3_lt_1mm"] = auc(p[dry], y[dry]); sc["cv_auc_fail_wet"] = auc(p[~dry], y[~dry])
    pd.DataFrame([sc]).T.rename(columns={0: "value"}).to_csv(os.path.join(a.out, "scores.csv"))
    lv = level_index(p)
    pd.DataFrame([{"level": LEVEL_NAMES[k], "tests": int((lv == k).sum()), "share_failed": y[lv == k].mean(),
                   "share_far_over": y3[lv == k].mean()} for k in range(4)]).to_csv(os.path.join(a.out, "levels.csv"), index=False)
    print("weights", np.round(b, 4).tolist(), "ranges", np.round(lo, 3).tolist(), np.round(hi, 3).tolist())
    print("CV AUC fail %.4f far %.4f; forward %.4f / %.4f; AUC 90%% range %.3f to %.3f" %
          (sc["cv_auc_fail"], sc["cv_auc_far_over"], sc["forward_auc_fail"], sc["forward_auc_far_over"], alo, ahi))


if __name__ == "__main__":
    main()
