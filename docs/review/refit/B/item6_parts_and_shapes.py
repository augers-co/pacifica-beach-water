"""Item 6: tests on parts of the record and other shapes for the model (inputs-tried F2, G). Usage: python3 -I item6_parts_and_shapes.py old|new
 (a) dry-day exploration (rain3 < 1 mm; and also < 1 mm in the 7 days before), ground-index-only model + each measure, seed 20261212 (cell c323)
 (b) two models by season / weather, one model with rain x ground (cell c325)
 (c) the 14 past-weather measures on all tests, on the dry season (May-Oct) and on dry days (cell c329)
 (d) past temperature / sunshine in place of the ground index (cell c331)
 (e) thresholds: deciles on dry days, steps in ground index or rain (cell c337)
Measures built from rain_context are the current record in both old and new (as in the earlier run); the dry-day SET and the base model depend on the table's rain3 and ground."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from features import build
which = sys.argv[1]; t = build(load(which)); c = con()
rc = pd.read_sql("select * from rain_context", c); rc["date"] = pd.to_datetime(rc.date); c.close()
y = t.failed.to_numpy(float); yrs = t.year.to_numpy(); g = t.group.to_numpy(); N = len(t); cty = g == "county"
R = np.log1p(t.rain3.to_numpy()); G = np.log10(np.maximum(t.ground.to_numpy(), 1)); one = np.ones(N); mo = t.date.dt.month.to_numpy()
def loyo(X, yy=None, yr=None): return cv_pred(X, y if yy is None else yy, yrs if yr is None else yr)
# ---------------- (a) dry days
tt = t.merge(rc.drop(columns=["rain_mm", "ground_idx"]), on="date", how="left")
tt["lg"] = G; tt["surfrider"] = (g == "surfrider").astype(float); doy = t.date.dt.dayofyear; tt["sin"] = np.sin(2 * np.pi * doy / 365.25); tt["cos"] = np.cos(2 * np.pi * doy / 365.25); tt["yr"] = t.year - 2024.0
C = {"days since rain (log)": np.log1p(tt.days_since_rain), "days since a storm (log)": np.log1p(tt.days_since_storm), "rain past 7 days (log)": np.log1p(tt.prev7), "rain past 14 days (log)": np.log1p(tt.prev14), "rain past 30 days (log)": np.log1p(tt.prev30),
     "size of last rain (log)": np.log1p(tt.last_event_mm), "season rain vs normal": tt.wy_pct_normal, "fast store (log)": np.log1p(tt.api_fast), "slow store (log)": np.log1p(tt.api_slow), "flow index (log)": np.log1p(tt.flow_idx),
     "tide height at sampling (m)": tt.tide_height_m.where(tt.usable_time == True), "highest predicted high water, day before": tt.T1, "sea level above prediction": tt.T2, "hour of sampling": tt.hour.where(tt.usable_time == True), "weekend": tt.weekend.astype(float),
     "most recent result (log10)": np.log10(tt.last_result_2to14d_as_written.clip(lower=1)), "Surfrider sampled": tt.surfrider, "year": tt.yr}
def run_dry(mask, label):
    rows = []
    for name, col in list(C.items()) + [("time of year (two terms)", None)]:
        d = tt[mask].copy()
        if col is not None:
            d["x"] = col[mask]; d = d.dropna(subset=["x"])
            if d.x.std() == 0: continue
            x = ((d.x - d.x.mean()) / d.x.std()).values[:, None]
        else: x = d[["sin", "cos"]].values
        yy = d.failed.values.astype(float); yr = d.year.values; Xb = np.column_stack([np.ones(len(d)), d.lg]); Xw = np.column_stack([Xb, x])
        a0 = auc(cv_pred(Xb, yy, yr), yy.astype(bool)); a1 = auc(cv_pred(Xw, yy, yr), yy.astype(bool)); w = fit_logistic(Xw, yy); lo = hi = np.nan
        if col is not None:
            gg = d.group.values; f_, lo_, hi_, bad = boot_w(Xw, yy, gg, np.ones(len(d), bool), [2], seed=20261212); lo, hi = lo_[0], hi_[0]
        rows.append(dict(tests=label, measure=name, n=len(d), failed=round(yy.mean(), 3), score_ground_only=a0, score_with=a1, change=a1 - a0, weight_per_sd=w[2] if col is not None else None, lo=lo, hi=hi, ground_weight_with=w[1]))
    return rows
dry = (t.rain3 < 1).to_numpy(); dry7 = dry & (tt.prev7 < 1).to_numpy()
print(which, "dry-day tests", int(dry.sum()), "dry 7+", int(dry7.sum()), flush=True)
oa = pd.DataFrame(run_dry(dry, "A") + run_dry(dry7, "B")); oa["rain_record_note"] = "set and ground-only base from table rain3/ground; measures from rain_context (current)"
oa.to_csv(OUT + f"item6a_dry_days_{which}.csv", index=False)
d_ = t[dry]; print("dry-day failed share", round(d_.failed.mean(), 3), "| by group", d_.groupby("group").failed.agg(["size", "mean"]).round(3).to_dict("index"))
print("ground-only score on dry sets:", oa[oa.measure == oa.measure.iloc[0]][["tests", "n", "score_ground_only"]].round(3).values.tolist())
thirds = pd.qcut(d_.ground, 3, labels=["driest", "mid", "wettest"]); print(pd.crosstab(thirds, d_.group, values=d_.failed, aggfunc="mean").round(2).to_string())
# ---------------- (b) two models
def loyo_split(parts):
    p = np.full(N, np.nan)
    for yr in np.unique(yrs):
        for m, X in parts:
            tr = m & (yrs != yr); te = m & (yrs == yr)
            if te.sum() == 0: continue
            p[te] = predict(X[te], fit_logistic(X[tr], y[tr]))
    return p
Xb = np.column_stack([one, R, G]); allm = np.ones(N, bool); dryS = np.isin(mo, [5, 6, 7, 8, 9, 10]); dryS2 = np.isin(mo, [4, 5, 6, 7, 8, 9, 10]); dryD = (t.rain3 < 1).to_numpy()
S = {"1 one model": [(allm, Xb)], "2a two by season (May-Oct dry)": [(dryS, Xb), (~dryS, Xb)], "2b two by season (Apr-Oct dry)": [(dryS2, Xb), (~dryS2, Xb)],
     "3 two by weather (dry: ground only)": [(dryD, np.column_stack([one, G])), (~dryD, Xb)], "3b two by weather (both inputs each)": [(dryD, Xb), (~dryD, Xb)], "4 one model + rain x ground": [(allm, np.column_stack([one, R, G, R * G]))]}
rows = []
for k, parts in S.items():
    p = loyo_split(parts); yb = y.astype(bool)
    rows.append(dict(structure=k, all=auc(p, yb), county=auc(p[cty], yb[cty]), surfrider=auc(p[~cty], yb[~cty]), dry_season=auc(p[dryS], yb[dryS]), rainy_season=auc(p[~dryS], yb[~dryS]), dry_days=auc(p[dryD], yb[dryD]), rain_days=auc(p[~dryD], yb[~dryD]), brier=float(np.mean((p - y) ** 2))))
ob = pd.DataFrame(rows); b0 = ob.iloc[0]
for cc in ["all", "county", "surfrider"]: ob["d_" + cc] = ob[cc] - b0[cc]
ob.to_csv(OUT + f"item6b_two_models_{which}.csv", index=False); print(ob.round(4).to_string())
print("tests: dry season", int(dryS.sum()), "failed", round(y[dryS].mean(), 3), "| rainy season", int((~dryS).sum()), round(y[~dryS].mean(), 3), "| dry days", int(dryD.sum()), "| rain days", int((~dryD).sum()), round(y[~dryD].mean(), 3))
s = dryS.astype(float); Xi = np.column_stack([one, R, G, s, s * R, s * G]); f_, lo_, hi_, bad = boot_w(Xi, y, g, allm, [3, 4, 5], seed=20261212)
for j, nm in enumerate(["level, dry season minus rainy", "rain weight, dry minus rainy", "ground weight, dry minus rainy"]): print(nm, round(f_[j], 2), round(lo_[j], 2), round(hi_[j], 2))
Xx = np.column_stack([one, R, G, R * G]); f2, lo2, hi2, bad = boot_w(Xx, y, g, allm, [3], seed=20261212); print("rain x ground weight", f2, lo2, hi2)
pd.DataFrame([{"term": nm, "w": f_[j], "lo": lo_[j], "hi": hi_[j]} for j, nm in enumerate(["level, dry season minus rainy", "rain weight, dry minus rainy", "ground weight, dry minus rainy"])] + [{"term": "rain x ground weight", "w": f2[0], "lo": lo2[0], "hi": hi2[0]}]).to_csv(OUT + f"item6b_two_models_weights_{which}.csv", index=False)
# ---------------- (c) past-weather averages on three sets
wxc = [c_ for c_ in t.columns if c_.startswith("wx|")]; sets = {"all 448": allm, "dry season (May-Oct)": dryS, "dry days": dryD}; rows = []
for sn, m in sets.items():
    for col in wxc:
        mm = m & t[col].notna().to_numpy(); yy = y[mm]; yr = yrs[mm]; cc = cty[mm]; x = t.loc[mm, col].values; sd = x.std(); z = (x - x.mean()) / sd
        Xb_ = np.column_stack([np.ones(mm.sum()), R[mm], G[mm]]); Xw = np.column_stack([Xb_, z]); pb, pw = cv_pred(Xb_, yy, yr), cv_pred(Xw, yy, yr)
        f_, lo_, hi_, bad = boot_w(Xw, yy, g[mm], np.ones(mm.sum(), bool), [2, 3], seed=20261212); yb = yy.astype(bool)
        rows.append(dict(tests=sn, measure=col[3:], n=int(mm.sum()), base=auc(pb, yb), with_=auc(pw, yb), change=auc(pw, yb) - auc(pb, yb), d_county=auc(pw[cc], yb[cc]) - auc(pb[cc], yb[cc]), d_surfrider=auc(pw[~cc], yb[~cc]) - auc(pb[~cc], yb[~cc]),
                         weight_per_sd=f_[1], lo=lo_[1], hi=hi_[1], sd=sd, ground_w=f_[0], ground_lo=lo_[0], ground_hi=hi_[0], corr_with_log_ground=float(np.corrcoef(x, G[mm])[0, 1])))
oc = pd.DataFrame(rows); oc.to_csv(OUT + f"item6c_past_weather_{which}.csv", index=False)
print(oc.groupby("tests").agg(n=("n", "first"), min_change=("change", "min"), max_change=("change", "max"), any_range_excludes_zero=("lo", lambda s: bool(((oc.loc[s.index, "lo"] > 0) | (oc.loc[s.index, "hi"] < 0)).any()))).round(4).to_string())
# ---------------- (d) in place of ground
w = pd.read_sql("select * from wx_extra_daily", con()); w["date"] = pd.to_datetime(w.date); w = w.set_index("date").sort_index().asfreq("D"); rows = []; pb = loyo(np.column_stack([one, R, G]))
print("rain + ground", round(auc(pb, y.astype(bool)), 4))
for col in ["temp_mean", "temp_max", "solar_mj"]:
    for k in [7, 14, 30, 60, 90]:
        x = w[col].shift(1).rolling(k, min_periods=k - 1).mean().reindex(t.date).values; z = (x - x.mean()) / x.std(); X = np.column_stack([one, R, z]); p = loyo(X); wt = fit_logistic(X, y)
        rows.append(dict(measure=f"{col} past {k} d, in place of ground", score=auc(p, y.astype(bool)), county=auc(p[cty], y[cty].astype(bool)), surfrider=auc(p[~cty], y[~cty].astype(bool)), weight_per_sd=wt[2]))
od = pd.DataFrame(rows); od.to_csv(OUT + f"item6d_weather_in_place_of_ground_{which}.csv", index=False); print(od.sort_values("score", ascending=False).head(3).round(4).to_string())
# ---------------- (e) thresholds
r3 = t.rain3.to_numpy(); gg = np.maximum(t.ground.to_numpy(), 1)
def nll(X, yy, b): z = X @ b; return np.sum(np.logaddexp(0, z)) - yy @ z
def loyo_build(build):
    p = np.zeros(N); chosen = []
    for u in np.unique(yrs):
        te = yrs == u; tr = ~te; Xf, info = build(tr); p[te] = predict(Xf(te), fit_logistic(Xf(tr), y[tr])); chosen.append(info)
    return p, chosen
def smooth(tr): return (lambda m: np.column_stack([one[m], R[m], G[m]])), None
gcuts = [4, 6, 10, 15, 25, 40, 60, 80, 100, 120, 150]; rcuts = [1, 2.5, 5, 10, 15, 25]
def gstep(tr):
    Xg = lambda c_: np.column_stack([one[tr], R[tr], (gg[tr] >= c_).astype(float)])
    best = min(gcuts, key=lambda c_: nll(Xg(c_), y[tr], fit_logistic(Xg(c_), y[tr])))
    return (lambda m: np.column_stack([one[m], R[m], (gg[m] >= best).astype(float)])), best
def rstep(tr):
    Xr = lambda c_: np.column_stack([one[tr], (r3[tr] >= c_).astype(float), G[tr]])
    best = min(rcuts, key=lambda c_: nll(Xr(c_), y[tr], fit_logistic(Xr(c_), y[tr])))
    return (lambda m: np.column_stack([one[m], (r3[m] >= best).astype(float), G[m]])), best
rows = []
for nm, bf in [("smooth (as now)", smooth), ("step in ground index", gstep), ("step in rain", rstep)]:
    p, ch = loyo_build(bf); yb = y.astype(bool); rows.append(dict(model=nm, all=auc(p, yb), county=auc(p[cty], yb[cty]), surfrider=auc(p[~cty], yb[~cty]), brier=float(np.mean((p - y) ** 2)), steps_chosen=str(ch)))
pb_, _ = loyo_build(smooth)
for nm, sv in [("ground index 100 or more", (gg >= 100).astype(float)), ("ground index 40 or more", (gg >= 40).astype(float)), ("rain 5 mm or more", (r3 >= 5).astype(float))]:
    X = np.column_stack([one, R, G, sv]); f_, lo_, hi_, bad = boot_w(X, y, g, allm, [3], seed=20261212); pw_, _ = loyo_build(lambda tr, sv=sv: ((lambda m: np.column_stack([one[m], R[m], G[m], sv[m]])), None))
    rows.append(dict(model="added step: " + nm, all=auc(pw_, y.astype(bool)), change_vs_smooth=auc(pw_, y.astype(bool)) - auc(pb_, y.astype(bool)), weight=f_[0], lo=lo_[0], hi=hi_[0]))
oe = pd.DataFrame(rows); oe.to_csv(OUT + f"item6e_thresholds_{which}.csv", index=False); print(oe.round(4).to_string())
