"""Group D (same-morning creek counts, county ocean tests only) and the Coalition's previous creek-mouth result on the county's own tests (creek-and-ocean.md items 2, 3).
Variants: 'saved' = review/creek_ocean_pairs.csv as saved (its rain3 and ground were built from the database by the _attach rule);
'rebuilt' = rain3 and ground recomputed here from weather_daily and rain_context (current record);
'earlier' = rain3 and ground replaced by the values in the table as fitted earlier (earlier download) on the dates the 448-test table has.
Code is the earlier cell (hold each of 2024, 2025, 2026 out in turn, training on the other two years; 2,000 re-draws seed 20261211, skipped draws counted)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P0 = pd.read_csv("/home/claude/results/review/creek_ocean_pairs.csv", parse_dates=["date"])
P0 = P0.rename(columns={"creek_linda_mar_bridge": "bridge", "creek_sanchez_adobe": "sanchez", "creek_peralta_bridge": "peralta", "creek_mouth": "mouth", "station5": "st5", "station7": "st7"}); P0["year"] = P0.date.dt.year
c = con(); wx = pd.read_sql("select date, precip_mm from weather_daily", c, parse_dates=["date"]).set_index("date").precip_mm.sort_index().fillna(0); rc = pd.read_sql("select date, ground_idx from rain_context", c, parse_dates=["date"]).set_index("date").ground_idx
variants = {"saved": P0.copy()}
R = P0.copy(); R["rain3"] = sum(wx.reindex(R.date - pd.Timedelta(days=k)).to_numpy() for k in range(3)); R["ground"] = rc.reindex(R.date).to_numpy(); variants["rebuilt"] = R
E_ = P0.copy(); ot = load("old"); ot = ot[ot.group == "county"].set_index("date")
E_["rain3"] = ot.rain3.reindex(E_.date).to_numpy(); E_["ground"] = ot.ground.reindex(E_.date).to_numpy(); variants["earlier"] = E_
lg = lambda x: np.log10(np.maximum(np.asarray(x, float), 1.0))
def design(d, cols):
    X = [np.ones(len(d)), np.log1p(d.rain3.to_numpy()), np.log10(np.maximum(d.ground.to_numpy(), 1))]
    for k in cols: X.append(lg(d[k]))
    return np.column_stack(X)
def safe_fit(X, y):
    if y.sum() == 0 or y.sum() == len(y): return None, "oneclass"
    try: b = fit_logistic(X, y)
    except Exception: return None, "singular"
    if not np.all(np.isfinite(b)): return None, "nonfinite"
    p = predict(X, b)
    if np.max(np.abs(X.T @ (y - p))) > 1e-6: return None, "notconverged"
    return b, ""
def cv(d, cols):
    y = (d.st5 > 104).astype(float).to_numpy(); X = design(d, cols); yr = d.year.to_numpy(); pf = np.full(len(y), np.nan); pb = pf.copy()
    for t in (2024, 2025, 2026):
        te = yr == t; tr = ~te
        if te.sum() == 0: continue
        b, _ = safe_fit(X[tr], y[tr]); pf[te] = predict(X[te], b); b0, _ = safe_fit(X[tr][:, :3], y[tr]); pb[te] = predict(X[te][:, :3], b0)
    ok = ~np.isnan(pf); return auc(pf[ok], y[ok]), auc(pb[ok], y[ok]), int(ok.sum())
def run(d, cols, label, item):
    d = d.dropna(subset=cols + ["st5", "rain3", "ground"]).reset_index(drop=True); y = (d.st5 > 104).astype(float).to_numpy(); X = design(d, cols)
    b, _ = safe_fit(X, y); rng = np.random.default_rng(SEED); n = len(d); W = []; sk = 0
    for _ in range(2000):
        i = rng.integers(0, n, n); bb, why = safe_fit(X[i], y[i])
        if bb is None: sk += 1
        else: W.append(bb[3:])
    W = np.array(W); af, ab, nn = cv(d, cols)
    r = {"item": item, "variant": label, "n": n, "fails": int(y.sum()), "base": ab, "with": af, "change": af - ab, "skipped_draws": sk}
    for k, cname in enumerate(cols):
        lo, hi = np.percentile(W[:, k], [5, 95]); r[f"w{k+1}"], r[f"w{k+1}_lo"], r[f"w{k+1}_hi"] = b[3 + k], lo, hi
    return r
rows = []
for vn, P in variants.items():
    base = P[P.st5.notna() & P.rain3.notna()].copy(); base = base.dropna(subset=["rain3", "ground"])
    for lab, cols in (("D1 Coalition creek-mouth count, same morning", ["mouth"]), ("D2 Linda Mar Bridge count, same morning", ["bridge"]), ("D3 Sanchez Adobe count, same morning", ["sanchez"]), ("D4 Peralta Bridge count, same morning", ["peralta"]), ("D5 Creek-mouth and Peralta Bridge counts together, same morning", ["mouth", "peralta"])):
        r = run(base, cols, lab, 2); r["rain_record"] = vn; rows.append(r); print(vn, lab, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    md = P[["date", "mouth"]].dropna().sort_values("date").reset_index(drop=True); prev = []
    for d_ in P.date:
        e = md[md.date < d_]; prev.append((e.date.iloc[-1], e.mouth.iloc[-1]) if len(e) else (pd.NaT, np.nan))
    P["prev_date"] = [p[0] for p in prev]; P["prev_mouth"] = [p[1] for p in prev]; P["gap"] = (P.date - P.prev_date).dt.days; P["prev_ok"] = P.gap.between(5, 9)
    base = P[P.st5.notna() & P.rain3.notna()].dropna(subset=["rain3", "ground"]); b3 = base[base.prev_ok].copy(); b3["prevm"] = b3.prev_mouth
    r = run(b3, ["prevm"], "D6 previous creek-mouth result (5-9 d earlier), county tests only (creek-and-ocean item 3)", 3); r["rain_record"] = vn; rows.append(r); print(vn, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()}, flush=True)
    x = b3.dropna(subset=["mouth"]); r = run(x, ["mouth"], "D7 ref: same-morning mouth on the item-3 mornings", 2); r["rain_record"] = vn; rows.append(r)
pd.DataFrame(rows).to_csv(OUT + "item5_creek_same_morning.csv", index=False)
