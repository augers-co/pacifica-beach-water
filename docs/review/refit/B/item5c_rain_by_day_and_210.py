"""Rain by day: differences between the three daily weights (as in the earlier cell) and per-group scores; and the baseline on the 210 tests of the automated-gauge test (gauge itself not rerunnable).
Usage: python3 -I item5c_rain_by_day_and_210.py old|new"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from features import build
which = sys.argv[1]; t = build(load(which)); y = t.failed.to_numpy(float); g = t.group.to_numpy(); yr = t.year.to_numpy(); N = len(t)
Z = np.column_stack([np.ones(N), np.log1p(t.p0), np.log1p(t.p1), np.log1p(t.p2), np.log10(np.maximum(t.ground, 1))])
rng = np.random.default_rng(SEED); idx = [np.flatnonzero(g == s) for s in np.unique(g)]
bw = np.array([fit_logistic(Z[i], y[i]) for i in (np.concatenate([rng.choice(a, len(a)) for a in idx]) for _ in range(2000))]); w = fit_logistic(Z, y)
out = {"w_day0": w[1], "w_day1": w[2], "w_day2": w[3], "d01": w[1] - w[2], "d02": w[1] - w[3], "d12": w[2] - w[3]}
for nm, d in [("d02", bw[:, 1] - bw[:, 3]), ("d01", bw[:, 1] - bw[:, 2]), ("d12", bw[:, 2] - bw[:, 3])]: out[nm + "_lo"], out[nm + "_hi"] = np.percentile(d, [5, 95])
B = base_X(t); pb = cv_pred(B, y, yr); pz = cv_pred(Z, y, yr); yb = y.astype(bool)
for lab, k in [("all", np.ones(N, bool)), ("county", g == "county"), ("surfrider", g == "surfrider")]: out["base_" + lab] = auc(pb[k], yb[k]); out["by_day_" + lab] = auc(pz[k], yb[k])
m = ((t.group == "county") & (t.date >= "2022-08-15")).to_numpy(); Bc = B[m]; yc = y[m]; yrc = yr[m]; pc = cv_pred(Bc, yc, yrc); pf = fwd_pred(Bc, yc, yrc)
out["county_from_2022-08-15_n"] = int(m.sum()); out["county_from_2022-08-15_base"] = auc(pc, yc.astype(bool)); print(which, {k: round(v, 4) for k, v in out.items()})
pd.DataFrame([out]).to_csv(OUT + f"item5c_rain_by_day_{which}.csv", index=False)
