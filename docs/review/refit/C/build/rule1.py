"""Can a rule simple enough to print on the page match the machine-learned forecast? Step 1: what each input does on its own."""
import pickle, warnings, sys
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
sys.path.insert(0, ".")
import feat
X = pickle.load(open("frames_extra.pkl", "rb"))
era = feat.q("SELECT date, precip_mm FROM weather_daily"); era["date"] = pd.to_datetime(era.date); era = era.set_index("date").precip_mm
def prep(df):
    df = df.copy().sort_values("date").reset_index(drop=True); d = df.date
    for k in range(3): df[f"p{k}"] = era.reindex(d - pd.Timedelta(days=k)).to_numpy()
    df["s3"] = df.p0 + df.p1 + df.p2
    df["month"] = d.dt.month
    # what would really be on hand: the county posts about a month late, so average the tests from 4 to 10 weeks back
    lag = []
    for i, t in enumerate(d):
        w = df[(d < t - pd.Timedelta(days=27)) & (d >= t - pd.Timedelta(days=70))]
        lag.append(w.logc.mean() if len(w) >= 2 else np.nan)
    df["lag_roll"] = lag
    return df
def tab(df, col, bins, labels, title):
    if col not in df.columns: return
    print(f"   {title}")
    g = pd.cut(df[col], bins, labels=labels)
    for lab in labels:
        s = df[g == lab]
        if len(s): print(f"      {lab:>22}: n={len(s):>3}  over {s.exceed.mean():>4.0%}  over 3x {s.serious.mean():>4.0%}  typical {10**s.logc.mean():>5.0f}")
for name in X:
    df = prep(X[name]); X[name] = df
    print(f"\n=== {name}: self_roll4 range {df.self_roll4.min():.2f}..{df.self_roll4.max():.2f}; temp7 terciles {df.temp7.quantile([1/3, 2/3]).round(1).tolist()}; log_ground quartiles {df.log_ground.quantile([.25,.5,.75]).round(2).tolist()}")
    for era_lab, sub in (("2015-2021", df[df.date < "2022-01-01"]), ("since 2022", df[df.date >= "2022-01-01"])):
        print(f" -- {era_lab}: n={len(sub)}, over {sub.exceed.mean():.0%}, over 3x {sub.serious.mean():.0%}")
        tab(sub, "s3", [-1, 1, 10, 25, 1e9], ["under 1 mm", "1-10 mm", "10-25 mm", "25+ mm"], "rain, 3 days to the test")
        tab(sub, "prev30", [-1, 10, 50, 1e9], ["under 10 mm", "10-50 mm", "50+ mm"], "rain, 30 days before")
        tab(sub, "days_since_rain", [-1, 2, 7, 30, 1e9], ["0-2 days", "3-7", "8-30", "30+"], "days since rain")
        tab(sub, "temp7", [-99, 12, 14.5, 99], ["under 12 C", "12-14.5 C", "over 14.5 C"], "air temp, 7-day mean")
        tab(sub, "self_roll4", [-9, 2.017, 2.494, 9], ["under limit", "1-3x limit", "over 3x"], "last four tests here, geometric mean")
        tab(sub, "lag_roll", [-9, 2.017, 2.494, 9], ["under limit", "1-3x limit", "over 3x"], "tests 4-10 weeks back (what is really posted)")
        tab(sub, "surf_roll4", [-9, 2.017, 2.494, 9], ["under limit", "1-3x limit", "over 3x"], "Surfrider creek mouth, last four")
        tab(sub, "log_ground", [-99] + df.log_ground.quantile([1/3, 2/3]).tolist() + [99], ["driest third", "middle", "wettest third"], "ground index")
        m = sub.groupby(sub.month).exceed.agg(["mean", "size"])
        print("   by month: " + "  ".join(f"{k}:{v['mean']:.0%}({int(v['size'])})" for k, v in m.iterrows()))
pickle.dump(X, open("rule_frames.pkl", "wb"))
