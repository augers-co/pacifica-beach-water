"""Item 4: the tide-height follow-up (C.2). Usage: python3 -I item4_tide_followup.py old|new
Same checks as the earlier cells: by group, difference between groups, by year, dry and rain days (rain3 < 1 mm), steadiness by quarter of tide height
(quarters re-cut on the same heights; share failed and mean hidden-year chance of the two-input model), doubtful times, direction by group, the 70% example."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
which = sys.argv[1]; T = load(which); T = T[T.tide_state.notna()].reset_index(drop=True)
y = T.failed.to_numpy(float); g = T.group.to_numpy(); yr = T.year.to_numpy(); h = T.tide_height_m.to_numpy(); B = base_X(T); Z = np.column_stack([B, h]); n = len(T)
rows = []
def est(label, m, Zm=Z, j=3):
    f, lo, hi, bad = boot_w(Zm, y, g, m, [j]); rows.append({"check": label, "tests": int(m.sum()), "weight": f[0], "lo5": lo[0], "hi95": hi[0], "failed_draws": bad}); print(label, int(m.sum()), f"{f[0]:+.2f} ({lo[0]:+.2f} to {hi[0]:+.2f})", flush=True)
allm = np.ones(n, bool)
est("all usable tests", allm); est("county only", g == "county"); est("surfrider only", g == "surfrider")
sf = (g == "surfrider").astype(float); est("difference, Surfrider minus county", allm, np.column_stack([B, h, sf, h * sf]), 5)
for t in np.unique(yr): est(f"year {t}", yr == t)
dry = (T.rain3 < 1).to_numpy(); est("dry days (under 1 mm)", dry); est("rain days", ~dry)
t5 = T.sampling_hour_recorded.to_numpy(); odd = (g == "surfrider") & (t5 >= 5) & (t5 < 6); est(f"leaving out {int(odd.sum())} Surfrider tests timed 05:00-06:00", ~odd)
# direction by group
Zd = np.column_stack([B, h, T.falling.to_numpy()])
for nm, m in [("all", allm), ("county", g == "county"), ("surfrider", g == "surfrider")]:
    f, lo, hi, bad = boot_w(Zd, y, g, m, [3, 4]); rows.append({"check": f"height+falling, {nm}: height", "tests": int(m.sum()), "weight": f[0], "lo5": lo[0], "hi95": hi[0]}); rows.append({"check": f"height+falling, {nm}: falling", "tests": int(m.sum()), "weight": f[1], "lo5": lo[1], "hi95": hi[1]})
    print("dir", nm, f, lo, hi)
pd.DataFrame(rows).to_csv(OUT + f"item4_tide_height_checks_{which}.csv", index=False)
# quarters
T["q"] = pd.qcut(h, 4); st = T.groupby("q", observed=True).agg(tests=("failed", "size"), failed=("failed", "mean"), far_over=("far_over", "mean"), model_chance=("base_hidden_year_chance", "mean")).round(3)
sg = T.groupby(["group", "q"], observed=True).agg(tests=("failed", "size"), failed=("failed", "mean"), model_chance=("base_hidden_year_chance", "mean")).round(3)
print(st.to_string()); print(sg.to_string())
pd.concat([st.reset_index().assign(group="all"), sg.reset_index()]).astype({"q": str}).to_csv(OUT + f"item4_tide_height_by_quarter_{which}.csv", index=False)
# direction counts, tide-state table (no model)
print(T.groupby(["group", "falling"]).agg(tests=("failed", "size"), failed=("failed", "mean"), expected=("base_hidden_year_chance", "mean")).round(2).to_string())
print(T.groupby("tide_state").agg(tests=("failed", "size"), failed=("failed", "mean"), far=("far_over", "mean")).round(2).to_string())
# the worked example: 70% at 0.3 m -> chance at 1.5 m with the fitted height weight
w = fit_logistic(Z, y)[3]; lg = np.log(0.7 / 0.3); p2 = 1 / (1 + np.exp(-(lg + w * (1.5 - 0.3)))); print("height weight", w, "70% at 0.3 m ->", p2)
pd.DataFrame([{"height_weight": w, "chance_at_1.5m_from_70pct_at_0.3m": p2}]).to_csv(OUT + f"item4_example_{which}.csv", index=False)
