"""Test the newly found public sources: does each add forecast skill on top of
everything already in the project?  Same walk-forward test as before."""
import pickle
import sys
import warnings

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor

warnings.filterwarnings("ignore")
import feat  # noqa: E402

sys.path.insert(0, feat.REPO + "/pipeline")
import features as rainctx  # noqa: E402  (the project's own rain-context builder)

P = pickle.load(open("frames.pkl", "rb"))
FR = P["frames"]
rng = np.random.default_rng(17)

# ------------------------------------------------------------ gauge rain (Pacifica 0.3 W, complete daily since 2008)
g = pd.read_pickle("gauges.pkl")["US1CASM0001"].mm
g = g.reindex(pd.date_range("2008-06-01", g.index.max(), freq="D"))
era = feat.q("SELECT date, precip_mm FROM weather_daily")
era["date"] = pd.to_datetime(era.date)
g = g.fillna(era.set_index("date").precip_mm.reindex(g.index)).fillna(0)
# the gauge is read about 7 am for the prior 24 h: index by the rain day so "yesterday" = this morning's reading
G = rainctx.build(g.shift(-1).dropna())
GAUGE = pd.DataFrame({
    "gr_prev1": G.prev1, "gr_prev3": G.prev3, "gr_prev7": G.prev7, "gr_prev14": G.prev14, "gr_prev30": G.prev30,
    "gr_days_since_rain": G.days_since_rain.clip(upper=120), "gr_days_since_storm": G.days_since_storm.clip(upper=180),
    "gr_log_event": np.log10(G.last_event_mm.clip(lower=0.5)), "gr_api_fast": G.api_fast, "gr_api_slow": G.api_slow,
    "gr_log_flow": np.log10(G.flow_idx.shift(1).clip(lower=0.5)), "gr_log_ground": np.log10(G.ground_idx.clip(lower=1)),
    "gr_wy_pct": G.wy_pct_normal.clip(upper=400)})

# ------------------------------------------------------------ sewage plant daily flow
pf = pd.read_pickle("plant_flow.pkl")
pf = pf.reindex(pd.date_range(pf.index.min(), pf.index.max(), freq="D")).interpolate(limit=3)
lp = np.log10(pf)
base = lp.shift(1).rolling(365, min_periods=180).quantile(0.10)          # the past year's dry-weather floor
PLANT = pd.DataFrame({"pf_1": lp.shift(1), "pf_7": lp.shift(1).rolling(7).mean(), "pf_excess1": lp.shift(1) - base,
                      "pf_excess7": lp.shift(1).rolling(7).mean() - base, "pf_excess30": lp.shift(1).rolling(30).mean() - base})
PLANT_LAG = pd.DataFrame({"pfl_excess30": (lp.rolling(30).mean() - base).shift(45), "pfl_30": lp.rolling(30).mean().shift(45)})  # as published ~6 weeks late

# ------------------------------------------------------------ waves and sea temperature (buoy 46237, San Francisco Bar)
b = pd.read_pickle("buoy46237.pkl")
yy = b["YY"] if "YY" in b else b["YYYY"]
t = pd.to_datetime(dict(year=yy, month=b.MM, day=b.DD, hour=b.hh, minute=b.mm), errors="coerce")
b["dt"] = (t.dt.tz_localize("UTC").dt.tz_convert("America/Los_Angeles").dt.tz_localize(None))
for c, bad in (("WVHT", 90), ("DPD", 90), ("APD", 90), ("MWD", 900), ("WTMP", 900)):
    b[c] = pd.to_numeric(b[c], errors="coerce").where(lambda s: s < bad)
h = b.dropna(subset=["dt"]).set_index("dt").sort_index()[["WVHT", "DPD", "MWD", "WTMP"]].resample("h").mean()
h["south"] = np.cos(np.deg2rad(h.MWD - 180))                              # +1 = swell from the south, -1 = from the north
h["power"] = np.log10((h.WVHT ** 2 * h.DPD).clip(lower=0.1))
WAVES = pd.DataFrame({"wv_h6": h.WVHT.shift(1).rolling(6, min_periods=2).mean(), "wv_h24": h.WVHT.shift(1).rolling(24, min_periods=6).mean(),
                      "wv_hmax72": h.WVHT.shift(1).rolling(72, min_periods=18).max(), "wv_period24": h.DPD.shift(1).rolling(24, min_periods=6).mean(),
                      "wv_south24": h.south.shift(1).rolling(24, min_periods=6).mean(), "wv_power24": h.power.shift(1).rolling(24, min_periods=6).mean(),
                      "sea_temp24": h.WTMP.shift(1).rolling(24, min_periods=6).mean(), "sea_temp_7d": h.WTMP.shift(1).rolling(168, min_periods=48).mean()})

# ------------------------------------------------------------ the county's other creeks and beaches, same sampling programme
r = pd.read_pickle("regional.pkl")
r = r[~r.StationName.str.contains("Linda Mar|San Pedro", na=False)].copy()
r = r[r.Analyte.isin(["Enterococcus", "E. coli"])]
r["date"] = pd.to_datetime(r.SampleDate, errors="coerce").dt.tz_localize(None).dt.normalize()
r["v"] = np.log10(pd.to_numeric(r.Result, errors="coerce").clip(lower=1))
r = r.dropna(subset=["date", "v"]).groupby(["date", "StationName", "Analyte"], as_index=False).v.max()
r["key"] = r.StationName + "|" + r.Analyte
st = r.groupby("key").v.agg(["mean", "std", "count"])
r = r[r.key.map(st["count"]) >= 150]
r["z"] = (r.v - r.key.map(st["mean"])) / r.key.map(st["std"])
r["creek"] = r.StationName.str.contains("Creek", na=False)
daily = r.groupby("date").agg(z=("z", "mean"), n=("z", "size"))
daily_creek = r[r.creek].groupby("date").z.mean()
print(f"regional: {r.key.nunique()} station-organism series, {r.StationName.nunique()} stations, {daily.index.min().date()} -> {daily.index.max().date()}, median {int(daily.n.median())} results per sampling day")
print("   stations:", sorted(r.StationName.str.split("-").str[0].unique())[:30])


def regional(dates):
    out = {"reg_prev": [], "reg_prev_creek": [], "reg_prev2": [], "reg_same": []}
    di, dv = daily.index.to_numpy(), daily.z.to_numpy()
    ci, cv = daily_creek.index.to_numpy(), daily_creek.to_numpy()
    for x in dates.to_numpy():
        a = (x - di) / np.timedelta64(1, "D")
        ac = (x - ci) / np.timedelta64(1, "D")
        out["reg_prev"].append(dv[(a >= 2) & (a <= 10)].mean() if ((a >= 2) & (a <= 10)).any() else np.nan)
        out["reg_prev_creek"].append(cv[(ac >= 2) & (ac <= 10)].mean() if ((ac >= 2) & (ac <= 10)).any() else np.nan)
        out["reg_prev2"].append(dv[(a >= 2) & (a <= 24)].mean() if ((a >= 2) & (a <= 24)).any() else np.nan)
        out["reg_same"].append(dv[(a >= -1) & (a <= 1)].mean() if ((a >= -1) & (a <= 1)).any() else np.nan)
    return pd.DataFrame(out, index=dates.index)


def auc(s, y):
    s, y = np.asarray(s, float), np.asarray(y, bool)
    if y.sum() == 0 or (~y).sum() == 0:
        return np.nan
    rk = pd.Series(s).rank().to_numpy()
    return (rk[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


def walk(df, cols):
    pred = pd.Series(np.nan, index=df.index)
    for ty in range(2019, 2027):
        tr, te = df[df.date.dt.year < ty], df[df.date.dt.year == ty]
        if len(te) < 15 or len(tr) < 100:
            continue
        use = [c for c in cols if tr[c].nunique(dropna=True) >= 2]
        m = HistGradientBoostingRegressor(max_depth=2, max_iter=150, learning_rate=0.05, l2_regularization=1.0, random_state=0)
        pred[te.index] = m.fit(tr[use], tr.logc).predict(te[use])
    return pred


out = {}
for name, pack in FR.items():
    df, Gp = pack["df"].copy(), pack["groups"]
    ALL = [c for g_ in Gp.values() for c in g_]
    d = df.date
    hr = df.ts.dt.floor("h")
    new = {"gauge rain": GAUGE.reindex(d).set_axis(df.index), "sewage plant flow": PLANT.reindex(d).set_axis(df.index),
           "plant flow, as published 6 wks late": PLANT_LAG.reindex(d).set_axis(df.index), "waves & sea temperature": WAVES.reindex(hr).set_axis(df.index)}
    reg = regional(d)
    new["other county stations, prior week"] = reg[["reg_prev", "reg_prev_creek", "reg_prev2"]]
    new["other county stations, same morning"] = reg[["reg_same"]]
    for k, v in new.items():
        df = pd.concat([df, v], axis=1)
    out[name] = df
    model_rain = Gp["rain"] + Gp["flow & ground"] + ["wy_pct", "wy_cum"]
    sets = {"everything so far": ALL}
    for k, v in new.items():
        sets[f"+ {k}"] = ALL + list(v.columns)
    sets["gauge rain REPLACING model rain"] = [c for c in ALL if c not in model_rain] + list(new["gauge rain"].columns) + ["donor_sg", "donor_pil", "donor_rise"]
    sets["+ all new (except same-morning)"] = ALL + [c for k, v in new.items() if k != "other county stations, same morning" for c in v.columns]
    preds = {k: walk(df, v) for k, v in sets.items()}
    oos = df[preds["everything so far"].notna()]
    y, y3, lc = oos.exceed.to_numpy(bool), oos.serious.to_numpy(bool), oos.logc.to_numpy()
    idx = [rng.integers(0, len(oos), len(oos)) for _ in range(1500)]
    ref = preds["everything so far"][oos.index].to_numpy()
    print("\n" + "=" * 118 + f"\n{name}   unseen-year samples n={len(oos)}\n" + "=" * 118)
    print(f"   {'inputs':40} {'AUC >std':9} {'AUC >3x':8} {'rank r':7}  gain vs everything-so-far: over standard [95% CI]        over 3x [95% CI]")
    for k in sets:
        s = preds[k][oos.index].to_numpy()
        line = f"   {k:40} {auc(s, y):.3f}     {auc(s, y3):.3f}    {spearmanr(s, lc)[0]:+.2f}"
        if k != "everything so far":
            dd = np.array([auc(s[i], y[i]) - auc(ref[i], y[i]) for i in idx])
            d3 = np.array([auc(s[i], y3[i]) - auc(ref[i], y3[i]) for i in idx])
            f = lambda a: f"{np.nanmean(a):+.3f} [{np.nanpercentile(a, 2.5):+.3f},{np.nanpercentile(a, 97.5):+.3f}] {'REAL' if np.nanpercentile(a, 2.5) > 0 else ('worse' if np.nanpercentile(a, 97.5) < 0 else '-')}"
            line += f"    {f(dd):38} {f(d3)}"
        print(line)
pickle.dump(out, open("frames_extra.pkl", "wb"))
