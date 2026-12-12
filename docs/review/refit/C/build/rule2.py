"""Step 2: one mutually exclusive 'rain state', plus warmth, ground and recent results. Are the effects stable year to year since 2022?"""
import pickle, warnings, sys
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
import feat
X = pickle.load(open("rule_frames.pkl", "rb"))
era = feat.q("SELECT date, precip_mm FROM weather_daily"); era["date"] = pd.to_datetime(era.date); era = era.set_index("date").precip_mm.sort_index()
print("daily rain record:", era.index.min().date(), "to", era.index.max().date(), "missing days:", int(era.isna().sum()))
def since(th):
    wet = (era >= th).to_numpy(); out = np.full(len(era), np.nan); last = None
    for i in range(len(era)):
        if wet[i]: last = i
        out[i] = np.nan if last is None else i - last
    return pd.Series(out, index=era.index)
SINCE = {th: since(th) for th in (1.0, 2.5, 5.0, 10.0)}
def add(df):
    df = df.copy(); d = df.date
    for th, s in SINCE.items(): df[f"since{th}"] = s.reindex(d).to_numpy()
    return df
for name in X: X[name] = add(X[name])
pickle.dump(X, open("rule_frames.pkl", "wb"))
df = X["County beach (LM5), enterococcus"]; r = df[df.date >= "2022-01-01"]
def show(sub, mask_labels, title):
    print(f"   {title}")
    for lab, m in mask_labels:
        s = sub[m(sub)]
        if len(s): print(f"      {lab:>34}: n={len(s):>3}  over {s.exceed.mean():>4.0%}  over 3x {s.serious.mean():>4.0%}  typical {10**s.logc.mean():>5.0f}")
for th in (1.0, 2.5, 5.0, 10.0):
    c = f"since{th}"
    show(r, [("rain 10+ mm in 3 days", lambda s: s.s3 >= 10), ("rain 1-10 mm in 3 days", lambda s: (s.s3 >= 1) & (s.s3 < 10)),
             (f"dry 3 days, {th} mm day 3-7 days ago", lambda s: (s.s3 < 1) & (s[c] >= 3) & (s[c] <= 7)),
             (f"dry 3 days, 8-14 days since", lambda s: (s.s3 < 1) & (s[c] >= 8) & (s[c] <= 14)),
             (f"dry 3 days, 15-30 days since", lambda s: (s.s3 < 1) & (s[c] >= 15) & (s[c] <= 30)),
             (f"dry 3 days, 30+ days since", lambda s: (s.s3 < 1) & (s[c] > 30)),
             ("dry 3 days, rain day 0-2 days ago", lambda s: (s.s3 < 1) & (s[c] <= 2))], f"LM5 since 2022, 'real rain' = a day with {th}+ mm")
print("\n-- same split, 2015-2021 (2.5 mm)")
o = df[df.date < "2022-01-01"]; c = "since2.5"
show(o, [("rain 10+ mm in 3 days", lambda s: s.s3 >= 10), ("rain 1-10 mm in 3 days", lambda s: (s.s3 >= 1) & (s.s3 < 10)),
         ("dry 3 days, rain 3-7 days ago", lambda s: (s.s3 < 1) & (s[c] >= 3) & (s[c] <= 7)), ("dry 3 days, 8-30 days", lambda s: (s.s3 < 1) & (s[c] >= 8) & (s[c] <= 30)),
         ("dry 3 days, 30+ days", lambda s: (s.s3 < 1) & (s[c] > 30))], "LM5 2015-2021")
print("\n-- year by year since 2022 (share over the limit, n)")
c = "since2.5"
def state(s):
    return np.select([s.s3 >= 10, s.s3 >= 1, (s[c] >= 3) & (s[c] <= 7)], ["wet", "light", "flushed"], "dry")
r = r.assign(state=state(r), yr=r.date.dt.year)
print(r.groupby(["yr", "state"]).exceed.agg(["mean", "size"]).unstack("state").round(2).to_string())
dry = r[r.state == "dry"]
print("\n dry days only (more than a week since 2.5 mm), n =", len(dry), " over", f"{dry.exceed.mean():.0%}")
for lab, col, cut in (("warm: 7-day air temp 14.5 C+", "temp7", 14.5), ("ground index in driest third", "log_ground", None), ("posted tests 4-10 wk back over 3x", "lag_roll", 2.494), ("posted tests 4-10 wk back over limit", "lag_roll", 2.017)):
    if col == "log_ground": m = dry.log_ground <= df.log_ground.quantile(1/3)
    else: m = dry[col] >= cut
    a, b = dry[m], dry[~m]
    print(f"   {lab:>38}: yes n={len(a):>3} over {a.exceed.mean():.0%} / 3x {a.serious.mean():.0%}   no n={len(b):>3} over {b.exceed.mean():.0%} / 3x {b.serious.mean():.0%}   by year (yes-no, pts): " +
          " ".join(f"{y}:{(g[m.reindex(g.index)].exceed.mean() - g[~m.reindex(g.index)].exceed.mean())*100:+.0f}" for y, g in dry.groupby("yr") if m.reindex(g.index).sum() >= 3 and (~m.reindex(g.index)).sum() >= 3))
print("\n dry days by month since 2022: " + "  ".join(f"{k}:{v['mean']:.0%}({int(v['size'])})" for k, v in dry.groupby(dry.date.dt.month).exceed.agg(["mean", "size"]).iterrows()))
print(" dry days by days-since-rain: " + "  ".join(f"{lab}:{g.exceed.mean():.0%}({len(g)})" for lab, g in dry.groupby(pd.cut(dry[c], [7, 14, 30, 60, 120, 999], labels=["8-14", "15-30", "31-60", "61-120", "120+"]))))
print(" ground index tercile cuts (log10):", df.log_ground.quantile([1/3, 2/3]).round(2).tolist(), "-> index", (10 ** df.log_ground.quantile([1/3, 2/3])).round(1).tolist())
