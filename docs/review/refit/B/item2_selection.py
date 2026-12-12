"""Item 2: automatic selection (stepwise and logistic) from 50 candidates, redone inside each hidden year.
Usage: python3 -I item2_selection.py old|new
 old = the 448-test table as fitted earlier (pooled_reruns_tests.csv) and the saved candidate frames, as in the earlier run.
 new = the current-record table (refit/pooled_tests.csv); every candidate built from rain is rebuilt from
       weather_daily / rain_context (current). Candidates NOT rebuilt (cannot be): the gauge-rain family gr_* (the gauge file is not in the repository).
Selection code is the earlier code, unchanged (forecast_lab/select_v02.py, searcy_recipe.py)."""
import sys, os, glob, sqlite3, time, json
sys.dont_write_bytecode = True
which = sys.argv[1]
UP = "/mnt/user-data/uploads/pacifica-beach-water/"
QD = UP + "data/session-backup-2026-11-19/forecast_lab/"
sys.path.insert(0, QD)
import numpy as np, pandas as pd
import searcy_recipe as R, select_v02 as S
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"
TBL = {"old": "/mnt/user-data/outputs/review/pooled_reruns_tests.csv", "new": "/mnt/user-data/outputs/docs/review/refit/pooled_tests.csv"}[which]
con = sqlite3.connect("file:" + UP + "data/pacifica.db?mode=ro", uri=True)
T = pd.read_csv(TBL, parse_dates=["date"]).rename(columns={"group": "source"})
F = pd.read_pickle(QD + "rule_frames.pkl"); parts = []
for key, src in [("County beach (LM5), enterococcus", "county"), ("Surfrider creek mouth, enterococcus", "surfrider")]:
    f = F[key]; f = f[(f.date >= "2022-01-01") & (f.date <= "2026-10-19")].merge(
        T[T.source == src][["date", "source", "result", "failed", "far_over", "rain3", "ground"]], on="date", validate="1:1"); parts.append(f)
f = pd.concat(parts).sort_values(["date", "source"]).reset_index(drop=True)
f["exceed"] = f.failed.astype(bool); f["serious"] = f.far_over.astype(bool); f["logc"] = np.log10(f.result.clip(lower=1))
era = pd.read_sql("SELECT date, precip_mm FROM weather_daily", con); td = pd.read_sql("SELECT dt, height_m FROM tide_hourly", con)
rcx = pd.read_sql("select * from rain_context", con, parse_dates=["date"]).set_index("date")
era["date"] = pd.to_datetime(era.date); era = era.set_index("date").precip_mm.sort_index(); d = f.date
q = np.array([era.reindex(d - pd.Timedelta(days=k)).to_numpy() for k in range(7)]); f["s2"] = q[:2].sum(0); f["s7"] = q.sum(0)
td["dt"] = pd.to_datetime(td.dt); td = td.sort_values("dt"); sec = lambda x: ((pd.to_datetime(x) - pd.Timestamp("1970-01-01")) / pd.Timedelta(seconds=1)).to_numpy().astype("int64")
tsec, th = sec(td.dt), pd.to_numeric(td.height_m).to_numpy(); base = sec(d); at = lambda h: np.interp(base + h * 3600, tsec, th)
f["tide9_h"] = at(9); f["tide9_ebb"] = (at(10) < at(8)).astype(float)
dd = td.assign(day=td.dt.dt.normalize()).groupby("day").height_m.agg(lambda s: pd.to_numeric(s).max() - pd.to_numeric(s).min()); f["tide_dayrange"] = dd.reindex(d).to_numpy()
rebuilt = []
if which == "new":
    for k in range(3): f[f"p{k}"] = q[k]
    f["s3"] = f.rain3.to_numpy()
    for c in ["prev14", "prev30", "days_since_rain", "days_since_storm", "api_fast", "api_slow", "wy_cum"]: f[c] = rcx[c].reindex(d).to_numpy()
    f["days_since_rain"] = f.days_since_rain.clip(upper=120); f["days_since_storm"] = f.days_since_storm.clip(upper=180)
    f["log_event"] = np.log10(rcx.last_event_mm.clip(lower=0.5)).reindex(d).to_numpy(); f["wy_pct"] = rcx.wy_pct_normal.clip(upper=400).reindex(d).to_numpy()
    f["log_flow"] = np.log10(rcx.flow_idx.clip(lower=0.5)).reindex(d - pd.Timedelta(days=1)).to_numpy()
    for thr in [1.0, 2.5, 5.0, 10.0]:
        lw = era.index.to_series().where(era >= thr).ffill(); f[f"since{thr}"] = (era.index.to_series() - lw).dt.days.astype(float).reindex(d).to_numpy()
    rebuilt = ["p0", "p1", "p2", "s3", "prev14", "prev30", "days_since_rain", "days_since_storm", "api_fast", "api_slow", "wy_cum", "log_event", "wy_pct", "log_flow", "since1.0", "since2.5", "since5.0", "since10.0", "s2", "s7", "log_ground"]
f["s3raw"] = f.rain3.to_numpy(); f["log_ground_frame"] = f.log_ground; f["log_ground"] = np.log10(np.maximum(f.ground, 1))
for c in S.RAW_LOG: f["L_" + c] = np.log10(np.where(f[c] <= 0, 0.005, f[c]))
cols, dropped = S.cands(f); print(which, len(f), f.source.value_counts().to_dict(), "candidates", len(cols), "dropped", dropped, "| rebuilt from current record:", rebuilt, flush=True)
t0 = time.time(); pr, models, years = S.run_folds(f, cols, "loyo"); print("loyo done", round(time.time() - t0), "s", flush=True)
y = f.exceed.to_numpy(bool); sr = f.serious.to_numpy(bool); g = f.source.to_numpy(); rows = []
for k, nm in (("T", "two-input"), ("M", "stepwise"), ("B", "logistic")):
    p = pr[k]; rows.append({"model": nm, "scheme": "hidden year", "all": R.auc(p, y), "county": R.auc(p[g == "county"], y[g == "county"]), "surfrider": R.auc(p[g == "surfrider"], y[g == "surfrider"]), "far_over": R.auc(p, sr), "brier": np.mean((p - y) ** 2)})
prf, modf, yf = S.run_folds(f, cols, "fwd"); m = np.isin(f.date.dt.year, yf)
for k, nm in (("T", "two-input"), ("M", "stepwise"), ("B", "logistic")):
    p = prf[k]; rows.append({"model": nm, "scheme": "forward", "all": R.auc(p[m], y[m]), "county": R.auc(p[m & (g == "county")], y[m & (g == "county")]), "surfrider": R.auc(p[m & (g == "surfrider")], y[m & (g == "surfrider")]), "far_over": R.auc(p[m], sr[m]), "brier": np.mean((p[m] - y[m]) ** 2)})
res = pd.DataFrame(rows).round(4); print(res.to_string(index=False))
boots = {}
for k in ("M", "B"):
    lo, hi = S.boot(f, pr, np.ones(len(f), bool), k); boots[k] = (float(lo), float(hi)); print(k, "minus two-input, 90% range", round(lo, 3), round(hi, 3))
    for yy in years: print(" ", k, "hide", yy, ":", ", ".join(models[k][yy]["selnames"]))
allm = {k: S.fit_sel(f, cols, k) for k in ("M", "B")}
for k in ("M", "B"): print(k, "all data:", ", ".join(f"{n} {b:+.2f}" for n, b in zip(allm[k]["selnames"], allm[k]["b"][1:])))
gmap = {S.nm(c): gg for gg, v in S.GROUPS.items() for c in v}; fate = []
for c in cols:
    r = {"candidate": c, "group": gmap[c]}
    for k, nm in (("M", "stepwise"), ("B", "logistic")):
        r[nm + "_rounds_of_5"] = sum(c in models[k][yy]["selnames"] for yy in years); r[nm + "_all_data"] = c in allm[k]["selnames"]
    fate.append(r)
fate = pd.DataFrame(fate); print(fate[(fate.stepwise_rounds_of_5 + fate.logistic_rounds_of_5) > 0].to_string(index=False))
res.to_csv(OUT + f"item2_selection_scores_{which}.csv", index=False); fate.to_csv(OUT + f"item2_selection_inputs_{which}.csv", index=False)
json.dump({"boot_minus_two_input_90": boots, "folds": {k: {str(yy): models[k][yy]["selnames"] for yy in years} for k in ("M", "B")}, "all_data": {k: list(zip(allm[k]["selnames"], map(float, allm[k]["b"][1:]))) for k in allm}, "n": len(f), "rebuilt": rebuilt}, open(OUT + f"item2_selection_detail_{which}.json", "w"), indent=1)
print("total", round(time.time() - t0), "s")
