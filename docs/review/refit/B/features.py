"""Per-test candidate features for the single-measure tests (Part B). Builds from the database and the files named in the plan.
Features that do not depend on rain are identical for the old and new tables."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

def _sec(x): return ((pd.to_datetime(x) - pd.Timestamp("1970-01-01")) / pd.Timedelta(seconds=1)).to_numpy().astype("int64")

def build(t):
    """t: table (old or new). Returns copy with extra columns."""
    t = t.copy(); c = con(); d = t.date
    wx = pd.read_sql("select date, precip_mm from weather_daily", c, parse_dates=["date"]).set_index("date").precip_mm.sort_index().fillna(0)
    for k in range(3): t[f"p{k}"] = wx.reindex(d - pd.Timedelta(days=k)).to_numpy()
    # frames: gauge rain on previous day (gauge file not in repository: as saved), county results 4-10 weeks old (bacteria)
    F = pd.read_pickle(QD + "rule_frames.pkl"); parts = []
    for key, src in [("County beach (LM5), enterococcus", "county"), ("Surfrider creek mouth, enterococcus", "surfrider")]:
        f = F[key]; parts.append(f[(f.date >= "2022-01-01") & (f.date <= "2026-10-19")][["date", "gr_prev1", "lag_roll"]].assign(group=src))
    t = t.merge(pd.concat(parts), on=["date", "group"], validate="1:1", how="left")
    td = pd.read_sql("select dt, height_m from tide_hourly", c, parse_dates=["dt"]).sort_values("dt")
    at = lambda h: np.interp(_sec(t.date) + h * 3600, _sec(td.dt), pd.to_numeric(td.height_m).to_numpy())
    t["ebb9"] = (at(10) < at(8)).astype(float); t["Lgr1"] = np.log10(np.where(t.gr_prev1 <= 0, 0.005, t.gr_prev1))
    t["logrec"] = np.log10(t.recent_public_result.where(t.recent_public_result > 0))
    # waves (not rain): hourly buoy record
    h = pd.read_pickle(OUT + "inputs/buoy46237_hourly_extended.pkl")
    end = (pd.Series(pd.to_datetime(t.date)) + pd.Timedelta(hours=8)).dt.tz_localize("America/Los_Angeles").dt.tz_convert("UTC").dt.tz_localize(None); out = []
    for e in end:
        w = h[(h.index > e - pd.Timedelta(hours=24)) & (h.index <= e)].dropna(subset=["WVHT"]); w3 = h[(h.index > e - pd.Timedelta(hours=72)) & (h.index <= e)].dropna(subset=["WVHT"])
        if len(w) < 12: out.append((np.nan,) * 3); continue
        ok = w.mwd.between(250, 340); out.append((w.WVHT.mean(), w3.WVHT.max() if len(w3) >= 18 else np.nan, (w.WVHT * ok).mean() if w.mwd.notna().sum() >= 12 else np.nan))
    o = pd.DataFrame(out, columns=["avg24", "max72", "west250"]); 
    for k in o: t[k] = o[k].values
    # groundwater stand-in (donor creeks' dry-weather flow)
    fl = pd.read_sql("select date, cfs, gauge from donor_flow_daily", c, parse_dates=["date"])
    W = fl[fl.gauge.isin(["pescadero", "san_gregorio", "pilarcitos"])].pivot_table(index="date", columns="gauge", values="cfs").asfreq("D")
    low7 = np.log10(W.rolling(7, min_periods=4).min().clip(lower=0.01)); bf = low7.mean(axis=1).where(low7.notna().sum(axis=1) >= 2)
    cs = bf[(bf.index >= "2000-01-01") & (bf.index <= "2021-12-31")]; cl = cs.groupby(cs.index.dayofyear).mean().reindex(range(1, 367)).interpolate(limit_direction="both")
    cl = pd.concat([cl.iloc[-15:], cl, cl.iloc[:15]]).rolling(31, center=True).mean().iloc[15:-15]
    prev = t.date - pd.Timedelta(days=1); t["bf"] = bf.reindex(prev).to_numpy(); t["anom"] = t.bf - cl.reindex(prev.dt.dayofyear).to_numpy()
    # Coalition creek-mouth count 5-9 days earlier (readings A and B)
    b = pd.read_sql('select collection_date d, entero from bwtf_lindamar where "site name" like "Creek Mouth%Coalition%"', c)
    b["date"] = pd.to_datetime(b.d).dt.normalize(); b = b[b.date != pd.Timestamp("2026-03-30")]
    cm = b.groupby("date").entero.max().dropna().sort_index(); cm = cm[cm > 0]
    def readA(dd):
        e = cm[cm.index < dd]
        if not len(e): return np.nan
        return e.iloc[-1] if 5 <= (dd - e.index[-1]).days <= 9 else np.nan
    def readB(dd):
        e = cm[(cm.index <= dd - pd.Timedelta(days=5)) & (cm.index >= dd - pd.Timedelta(days=9))]
        return e.iloc[-1] if len(e) else np.nan
    t["crkA"] = t.date.map(readA); t["crkB"] = t.date.map(readB)
    # weather past averages (wx_extra_daily)
    w = pd.read_sql("select * from wx_extra_daily", c); w["date"] = pd.to_datetime(w.date); w = w.set_index("date").sort_index().asfreq("D")
    F2 = {}
    for col, lab in [("temp_mean", "mean temperature"), ("temp_max", "maximum temperature"), ("solar_mj", "solar energy")]:
        for k in [3, 7, 14, 30]: F2[f"{lab}, past {k} days"] = w[col].shift(1).rolling(k, min_periods=k - 1).mean()
    cl2 = w.loc["2000":"2021", "temp_mean"].dropna(); dd_ = cl2.index.dayofyear.values
    H = lambda x: (lambda a: np.column_stack([np.ones(len(a)), np.sin(a), np.cos(a), np.sin(2 * a), np.cos(2 * a)]))(2 * np.pi * np.asarray(x) / 365.25)
    beta = np.linalg.lstsq(H(dd_), cl2.values, rcond=None)[0]; normal = pd.Series(H(w.index.dayofyear.values) @ beta, index=w.index); an = w.temp_mean - normal
    for k in [7, 30]: F2[f"temperature against normal, past {k} days"] = an.shift(1).rolling(k, min_periods=k - 1).mean()
    for k, v in F2.items(): t["wx|" + k] = v.reindex(t.date).values
    c.close()
    return t

WX_NAMES = None
