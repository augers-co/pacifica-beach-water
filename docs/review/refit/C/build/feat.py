"""Feature library for the full forecast test. Every input is computed from
information available BEFORE the sample moment (no same-day lab results, no
rain after the sample hour)."""
import json
import sqlite3
import sys
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
REPO = "/mnt/user-data/uploads/pacifica-beach-water"
DB = REPO + "/data/pacifica.db"
sys.path.insert(0, REPO + "/pipeline")

GROUPS = {
    "rain": ["r6", "r24", "r72", "r168", "rmax72", "hrs_since_rain", "prev14", "prev30",
             "days_since_rain", "days_since_storm", "log_event", "api_fast", "api_slow"],
    "flow & ground": ["log_flow", "log_ground", "donor_sg", "donor_pil", "donor_rise"],
    "season & winter": ["wy_pct", "wy_cum", "doy_sin", "doy_cos", "trend"],
    "warmth, sun, fog": ["temp7", "temp3", "tmax1", "solar3", "solar1", "sky72", "sky_am"],
    "tide": ["tide_h", "tide_dh", "tide_ebb", "tide_range", "hrs_since_high", "hrs_since_low", "last_low_h"],
    "time of sample": ["hour", "dow", "weekend"],
    "spills": ["spill_gal7", "spill_gal30", "days_since_spill"],
}


def secs(x):
    """Seconds since epoch, independent of pandas' datetime resolution."""
    return ((pd.to_datetime(x) - pd.Timestamp("1970-01-01")) / pd.Timedelta(seconds=1)).to_numpy().astype("int64")


def q(sql):
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql(sql, con)
    finally:
        con.close()


# ---------------------------------------------------------------- sample series
def ceden(station_like, analyte_like, start="2015-01-01"):
    df = q(f"""SELECT SampleDate, CollectionTime, Result FROM ceden_raw
               WHERE StationName LIKE '{station_like}' AND Analyte LIKE '{analyte_like}'""")
    df["date"] = pd.to_datetime(df.SampleDate).dt.tz_localize(None).dt.normalize()
    t = pd.to_datetime(df.CollectionTime, errors="coerce")
    df["hour"] = t.dt.hour + t.dt.minute / 60
    df["value"] = pd.to_numeric(df.Result, errors="coerce")
    g = (df.dropna(subset=["value"]).groupby("date", as_index=False)
         .agg(hour=("hour", "first"), value=("value", "max")).sort_values("date"))
    g.loc[g.hour.isna() | (g.hour < 5), "hour"] = np.nan
    return _finish(g[g.date >= start])


def bwtf(start="2015-01-01"):
    df = q("""SELECT collection_date, "collection time (America/Los_Angeles)" AS ctime, entero
              FROM bwtf_lindamar WHERE "site name" = 'Linda Mar Beach/San Pedro Creek'""")
    df["date"] = pd.to_datetime(df.collection_date, errors="coerce").dt.normalize()
    t = pd.to_datetime(df.ctime, errors="coerce")
    df["hour"] = t.dt.hour + t.dt.minute / 60
    df["value"] = pd.to_numeric(df.entero, errors="coerce")
    g = (df.dropna(subset=["value", "date"]).groupby("date", as_index=False)
         .agg(hour=("hour", "first"), value=("value", "max")).sort_values("date"))
    g.loc[g.hour.isna() | (g.hour < 5) | (g.hour > 20), "hour"] = np.nan
    return _finish(g[g.date >= start])


def coalition():
    """Weekly geometric mean across the four creek sites, per organism, from the
    archived full-history workbook plus the current files."""
    import parse_lmwq as P
    parts = [P.parse_sheet(REPO + "/data/lmwq/archive/enterococcus_2024-07-08_to_2026-07-20.xlsx", "ent"),
             P.parse_sheet(REPO + "/data/lmwq/enterococcus.xlsx", "ent"),
             P.parse_sheet(REPO + "/data/lmwq/ecoli.xlsx", "ecoli")]
    df = pd.concat(parts, ignore_index=True)
    df.loc[df.date == "2026-07-05", "date"] = pd.Timestamp("2026-07-06")
    df = df[df.org.str.contains("Coalition", na=False)].copy()
    df["site"] = df.site.str.replace("San Pedro Creek Mouth", "San Pedro Cr Mouth")
    df = df.groupby(["date", "analyte", "site"], as_index=False).value.max()
    df["logv"] = np.log10(df.value.clip(lower=1))
    out = {}
    for a in ("ent", "ecoli"):
        g = df[df.analyte == a].groupby("date").logv.agg(["mean", "count"])
        out[a] = g[g["count"] >= 2]["mean"].rename("logv").reset_index()
    return out, df


def _finish(g):
    g = g.copy()
    g["hour_known"] = g.hour.notna()
    g["hour"] = g.hour.fillna(g.hour.median())
    g["ts"] = g.date + pd.to_timedelta((g.hour * 60).round(), unit="m")
    g["logc"] = np.log10(g.value.clip(lower=1))
    return g.reset_index(drop=True)


# ---------------------------------------------------------------- context
class Context:
    def __init__(self):
        rc = q("SELECT * FROM rain_context")
        rc["date"] = pd.to_datetime(rc.date)
        self.rc = rc.set_index("date")
        ex = q("SELECT * FROM wx_extra_daily")
        ex["date"] = pd.to_datetime(ex.date)
        self.ex = ex.set_index("date").sort_index()
        rh = q("SELECT dt, precip_mm FROM rain_hourly")
        rh["dt"] = pd.to_datetime(rh.dt)
        rh = rh.set_index("dt").precip_mm.astype(float).fillna(0).asfreq("h").fillna(0)
        self.rh_t0 = rh.index[0]
        self.rh_cum = np.concatenate([[0.0], np.cumsum(rh.to_numpy())])
        self.rh_max72 = rh.rolling(72).max().to_numpy()
        wet = np.where(rh.to_numpy() >= 0.5, np.arange(len(rh)), -1)
        self.rh_lastwet = np.maximum.accumulate(wet)
        self.rh_n = len(rh)
        td = q("SELECT dt, height_m FROM tide_hourly")
        td["dt"] = pd.to_datetime(td.dt)
        td = td.sort_values("dt")
        self.t_sec = secs(td.dt)
        self.t_h = pd.to_numeric(td.height_m).to_numpy()
        h = self.t_h
        hi = np.where((h[1:-1] > h[:-2]) & (h[1:-1] >= h[2:]))[0] + 1
        lo = np.where((h[1:-1] < h[:-2]) & (h[1:-1] <= h[2:]))[0] + 1
        self.hi_sec, self.lo_sec, self.lo_h = self.t_sec[hi], self.t_sec[lo], h[lo]
        s = pd.Series(h)
        self.t_range = (s.rolling(25, center=True).max() - s.rolling(25, center=True).min()).to_numpy()
        sky = q("SELECT valid, skyc1 FROM asos_haf")
        sky["dt"] = pd.to_datetime(sky.valid).dt.floor("h")
        c = sky.skyc1.str.strip()
        sky["ovc"] = np.where(c.isin(["OVC", "BKN", "VV"]), 1.0, np.where(c.isin(["CLR", "FEW", "SCT"]), 0.0, np.nan))
        self.sky = sky.groupby("dt").ovc.mean().asfreq("h")
        dn = q("SELECT date, cfs, gauge FROM donor_flow_daily")
        dn["date"] = pd.to_datetime(dn.date)
        dn["cfs"] = pd.to_numeric(dn.cfs, errors="coerce")
        self.donor = dn.pivot_table(index="date", columns="gauge", values="cfs").sort_index()
        sp = pd.DataFrame(json.load(open(REPO + "/pipeline/ledger_data.json"))["spills"])
        sp["date"] = pd.to_datetime(sp.d)
        self.spills = sp.sort_values("date")

    def features(self, s):
        """s: frame with date (normalized) and ts (sample moment)."""
        f = pd.DataFrame(index=s.index)
        d, ts = s.date, s.ts
        # --- rain up to the sample hour (hourly record, 2015->)
        i = ((ts.dt.floor("h") - self.rh_t0) / pd.Timedelta(hours=1)).to_numpy()
        ok = (i >= 168) & (i < self.rh_n)
        ii = np.where(ok, i, 168).astype(int)
        for w in (6, 24, 72, 168):
            f[f"r{w}"] = np.where(ok, self.rh_cum[ii] - self.rh_cum[ii - w], np.nan)
        f["rmax72"] = np.where(ok, self.rh_max72[ii - 1], np.nan)
        lw = self.rh_lastwet[ii - 1]
        f["hrs_since_rain"] = np.where(ok, np.where(lw >= 0, np.minimum(ii - 1 - lw, 24 * 60), 24 * 60), np.nan)
        # --- daily rain context: values defined through the prior day
        rc = self.rc.reindex(d).reset_index(drop=True)
        rc.index = s.index
        for c in ("prev14", "prev30", "days_since_rain", "days_since_storm", "api_fast", "api_slow", "wy_cum"):
            f[c] = rc[c]
        f["days_since_rain"] = f.days_since_rain.clip(upper=120)
        f["days_since_storm"] = f.days_since_storm.clip(upper=180)
        f["log_event"] = np.log10(rc.last_event_mm.clip(lower=0.5))
        f["wy_pct"] = rc.wy_pct_normal.clip(upper=400)
        # flow index includes same-day rain by construction: take yesterday's
        y = self.rc.reindex(d - pd.Timedelta(days=1)).reset_index(drop=True)
        y.index = s.index
        f["log_flow"] = np.log10(y.flow_idx.clip(lower=0.5))
        f["log_ground"] = np.log10(rc.ground_idx.clip(lower=1))
        # --- measured flow at neighbouring gauged creeks (day before)
        dn = np.log10(self.donor.clip(lower=0.01))
        for col, g in (("donor_sg", "san_gregorio"), ("donor_pil", "pilarcitos")):
            v = dn[g].reindex(d - pd.Timedelta(days=1))
            f[col] = v.to_numpy()
        base = dn["san_gregorio"].shift(2).rolling(30, min_periods=10).median()
        f["donor_rise"] = (dn["san_gregorio"].shift(1) - base).reindex(d).to_numpy()
        # --- season, winter carry-over, long drift
        doy = d.dt.dayofyear
        f["doy_sin"], f["doy_cos"] = np.sin(2 * np.pi * doy / 365), np.cos(2 * np.pi * doy / 365)
        f["trend"] = d.dt.year + doy / 365 - 2015
        # --- warmth, sunlight, sky cover (all prior days / prior hours)
        tm, sol, tmx = self.ex.temp_mean, self.ex.solar_mj, self.ex.temp_max
        f["temp7"] = tm.shift(1).rolling(7, min_periods=4).mean().reindex(d).to_numpy()
        f["temp3"] = tm.shift(1).rolling(3, min_periods=2).mean().reindex(d).to_numpy()
        f["tmax1"] = tmx.shift(1).reindex(d).to_numpy()
        f["solar3"] = sol.shift(1).rolling(3, min_periods=2).mean().reindex(d).to_numpy()
        f["solar1"] = sol.shift(1).reindex(d).to_numpy()
        hr = ts.dt.floor("h")
        f["sky72"] = self.sky.shift(1).rolling(72, min_periods=24).mean().reindex(hr).to_numpy()
        f["sky_am"] = self.sky.shift(1).rolling(6, min_periods=2).mean().reindex(hr).to_numpy()
        # --- tide at the sample minute
        sec = secs(ts)
        f["tide_h"] = np.interp(sec, self.t_sec, self.t_h)
        f["tide_dh"] = np.interp(sec + 1800, self.t_sec, self.t_h) - np.interp(sec - 1800, self.t_sec, self.t_h)
        f["tide_ebb"] = (f.tide_dh < -0.05).astype(float)
        k = np.clip(np.searchsorted(self.t_sec, sec), 0, len(self.t_sec) - 1)
        f["tide_range"] = self.t_range[k]
        ih = np.clip(np.searchsorted(self.hi_sec, sec, side="right") - 1, 0, None)
        il = np.clip(np.searchsorted(self.lo_sec, sec, side="right") - 1, 0, None)
        f["hrs_since_high"] = np.clip((sec - self.hi_sec[ih]) / 3600, 0, 14)
        f["hrs_since_low"] = np.clip((sec - self.lo_sec[il]) / 3600, 0, 14)
        f["last_low_h"] = self.lo_h[il]
        # --- time of sample
        f["hour"] = s.hour
        f["dow"] = d.dt.dayofweek
        f["weekend"] = (d.dt.dayofweek >= 5).astype(float)
        # --- reported sewer spills reaching surface water
        sd, sg = self.spills.date.to_numpy(), self.spills.gal.to_numpy(float)
        dd = d.to_numpy()
        g7, g30, dss = [], [], []
        for x in dd:
            age = (x - sd) / np.timedelta64(1, "D")
            g7.append(sg[(age >= 0) & (age <= 7)].sum())
            g30.append(sg[(age >= 0) & (age <= 30)].sum())
            past = age[age >= 0]
            dss.append(min(past.min(), 730) if len(past) else 730)
        f["spill_gal7"], f["spill_gal30"], f["days_since_spill"] = np.log10(np.array(g7) + 1), np.log10(np.array(g30) + 1), dss
        return f


def state(target_dates, series, prefix, min_age=1, max_age=28):
    """Lagged readings from a sample series: only readings at least `min_age`
    days older than the target date are used."""
    sd = series.date.to_numpy()
    sv = series.logv.to_numpy() if "logv" in series else series.logc.to_numpy()
    out = {f"{prefix}_last": [], f"{prefix}_age": [], f"{prefix}_roll4": [], f"{prefix}_max4": []}
    for x in target_dates.to_numpy():
        j = np.searchsorted(sd, x - np.timedelta64(min_age, "D"), side="right")
        if j == 0:
            for k in out:
                out[k].append(np.nan)
            continue
        age = (x - sd[j - 1]) / np.timedelta64(1, "D")
        recent = sv[max(0, j - 4):j]
        fresh = age <= max_age
        out[f"{prefix}_last"].append(sv[j - 1] if fresh else np.nan)
        out[f"{prefix}_age"].append(min(age, 90))
        out[f"{prefix}_roll4"].append(recent.mean() if (age <= 60 and len(recent) >= 2) else np.nan)
        out[f"{prefix}_max4"].append(recent.max() if (age <= 60 and len(recent) >= 2) else np.nan)
    return pd.DataFrame(out, index=target_dates.index)
