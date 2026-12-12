"""Item 7: Appendix F checks that use the model. Usage: python3 -I item7_appendixF.py old|new
 (1) groundwater stand-in (F.5): fits a-e, correlation with log ground index, dry-day shares above/below normal (cell c261)
 (2) warmth (F.5): log10 counts regressed on temperature measures with rain and ground index in the model, ocean tests and creek sites (cell c334)
 (3) F.3: 'once rain and the ground index are accounted for, the creek-mouth count adds nothing' = item5_creek_same_morning.py (run separately)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from features import build
which = sys.argv[1]; t = build(load(which)); c = con()
y = t.failed.to_numpy(float); yr = t.year.to_numpy(); g = t.group.to_numpy(); N = len(t); m = t.bf.notna().to_numpy(); one = np.ones(N); r = np.log1p(t.rain3.to_numpy()); lg = np.log10(np.maximum(t.ground.to_numpy(), 1))
tb = pd.read_sql("select date, baseflow_cfs from baseflow_daily", c, parse_dates=["date"]).set_index("date").baseflow_cfs
print(which, "tests with measure", int(m.sum()), "| correlation with log ground index (measure):", round(float(pd.Series(t.bf.to_numpy()).corr(pd.Series(lg))), 3), "| anomaly:", round(float(pd.Series(t.anom.to_numpy()).corr(pd.Series(lg))), 3), "| anomaly sd", round(float(t.anom.std()), 2))
bfv = t.bf.fillna(0).to_numpy(); an = t.anom.fillna(0).to_numpy()
fits = {"a. rain + ground index": (np.column_stack([one, r, lg]), [1, 2]), "b. rain + creek-flow measure": (np.column_stack([one, r, bfv]), [1, 2]), "c. rain + ground index + creek-flow measure": (np.column_stack([one, r, lg, bfv]), [2, 3]), "d. rain + ground index + flow above normal": (np.column_stack([one, r, lg, an]), [2, 3]), "e. rain + flow above normal only": (np.column_stack([one, r, an]), [2])}
rows = []
for nm, (M, j) in fits.items():
    p = cv_pred(M, y, yr, m); yb = y.astype(bool); f, lo, hi, bad = boot_w(M, y, g, m, j)
    row = {"model": nm, "tests": int(m.sum()), "all": auc(p[m], yb[m]), "county": auc(p[m & (g == "county")], yb[m & (g == "county")]), "surfrider": auc(p[m & (g == "surfrider")], yb[m & (g == "surfrider")]), "brier": float(np.mean((p[m] - y[m]) ** 2)), "weights": "; ".join(f"{a:+.2f} ({b:+.2f} to {cc:+.2f})" for a, b, cc in zip(f, lo, hi))}
    for k in range(len(j)): row[f"w{k+1}"], row[f"w{k+1}_lo"], row[f"w{k+1}_hi"] = f[k], lo[k], hi[k]
    rows.append(row); print(row["model"], round(row["all"], 4), round(row["county"], 4), round(row["surfrider"], 4), round(row["brier"], 4), row["weights"], flush=True)
pd.DataFrame(rows).to_csv(OUT + f"item7_groundwater_standin_{which}.csv", index=False)
d = t[m & (t.rain3 < 1)].copy(); d["above"] = np.where(d.anom > 0, "above normal", "below normal"); d["third"] = pd.qcut(d.ground, 3, labels=["driest third", "middle third", "wettest third"])
print("dry-day tests", len(d)); print(d.groupby("above").failed.agg(["size", "mean"]).round(3).to_string()); print(d.groupby(["group", "above"]).failed.agg(["size", "mean"]).round(2).to_string())
d.groupby("above").failed.agg(["size", "mean"]).to_csv(OUT + f"item7_dry_day_shares_{which}.csv")
# ---- warmth
w = pd.read_sql("select * from wx_extra_daily", c); w["date"] = pd.to_datetime(w.date); w = w.set_index("date").sort_index().asfreq("D")
cl = w.loc["2000":"2021", "temp_mean"].dropna(); H = lambda d_: (lambda a: np.column_stack([np.ones(len(a)), np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)]))(2 * np.pi * np.asarray(d_) / 365.25)
beta = np.linalg.lstsq(H(cl.index.dayofyear), cl.values, rcond=None)[0]; normal = pd.Series(H(w.index.dayofyear) @ beta, index=w.index)
t7 = w.temp_mean.shift(1).rolling(7).mean(); TT = {"temp7": t7, "temp7 vs normal": (w.temp_mean - normal).shift(1).rolling(7).mean(), "temp7 vs prior 30 days": t7 - w.temp_mean.shift(8).rolling(30).mean()}
wd = pd.read_sql("select date, precip_mm from weather_daily", c, parse_dates=["date"]); r3 = wd.set_index("date").precip_mm.sort_index().fillna(0).rolling(3).sum()
rc = pd.read_sql("select date, ground_idx from rain_context", c, parse_dates=["date"]); gr = rc.set_index("date").ground_idx
S = {"ocean, county + Surfrider (enterococcus)": pd.DataFrame({"date": t.date, "count": t.result, "rain3": t.rain3, "ground": t.ground})}
b = pd.read_sql('select "site name" s, collection_date d, entero, ecoli from bwtf_lindamar where "site name" like "%Coalition%"', c); b["date"] = pd.to_datetime(b.d).dt.normalize(); b = b[b.date != pd.Timestamp("2026-03-30")]; b["place"] = b.s.str.split(" - ").str[0]
for ind, col in [("enterococcus", "entero"), ("E. coli", "ecoli")]:
    for pl in ["Linda Mar Bridge", "Adobe Sanchez", "Peralta Bridge", "Creek Mouth"]:
        x = b[b.place == pl].groupby("date")[col].max().dropna(); x = x[x > 0]
        S[f"creek {pl} ({ind})"] = pd.DataFrame({"date": x.index, "count": x.values, "rain3": r3.reindex(x.index).values, "ground": gr.reindex(x.index).values})
rows = []; rng = np.random.default_rng(20261212); ols = lambda X, yy: np.linalg.lstsq(X, yy, rcond=None)[0]
for name, d in S.items():
    d = d.dropna().copy(); d = d[d["count"] > 0]
    for dry in [False, True]:
        e = d[d.rain3 < 1] if dry else d
        for tn, ts in TT.items():
            x = ts.reindex(e.date).values; ok = ~np.isnan(x); yy = np.log10(e["count"].values[ok]); x = x[ok]
            X = np.column_stack([np.ones(len(yy)), np.log1p(e.rain3.values[ok]), np.log10(np.maximum(e.ground.values[ok], 1)), x])
            if dry: X = X[:, [0, 2, 3]]
            bf_ = ols(X, yy); n = len(yy); bs = np.array([ols(X[i], yy[i])[-1] for i in (rng.integers(0, n, n) for _ in range(2000))])
            rows.append(dict(counts=name, mornings="dry" if dry else "all", measure=tn, n=n, per_degC=bf_[-1], lo=np.quantile(bs, .05), hi=np.quantile(bs, .95), times_per_3C=10 ** (3 * bf_[-1])))
o = pd.DataFrame(rows); o.to_csv(OUT + f"item7_counts_and_temperature_{which}.csv", index=False)
print(o[o.measure == "temp7 vs normal"].round(3).to_string())
