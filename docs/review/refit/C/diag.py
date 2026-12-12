import sqlite3, numpy as np, pandas as pd
FL="/mnt/user-data/uploads/pacifica-beach-water/data/session-backup-2026-11-19/forecast_lab/"
DB="/mnt/user-data/uploads/pacifica-beach-water/data/pacifica.db"
f=pd.read_pickle(FL+"rule_frames.pkl")["County beach (LM5), enterococcus"].sort_values("date").reset_index(drop=True)
con=sqlite3.connect(DB)
w=pd.read_sql("select date,precip_mm from weather_daily",con); w["date"]=pd.to_datetime(w.date); w=w.set_index("date").precip_mm.astype(float)
rc=pd.read_sql("select * from rain_context",con); rc["date"]=pd.to_datetime(rc.date); rc=rc.set_index("date")
print("rows",len(f),"dates",f.date.min().date(),f.date.max().date(),"weather_daily",w.index.min().date(),w.index.max().date())
d=f.date
new={}
new["p0"]=w.reindex(d).to_numpy(); new["p1"]=w.reindex(d-pd.Timedelta(days=1)).to_numpy(); new["p2"]=w.reindex(d-pd.Timedelta(days=2)).to_numpy()
new["s3"]=new["p0"]+new["p1"]+new["p2"]
new["log_ground"]=np.log10(rc.ground_idx.reindex(d).clip(lower=1)).to_numpy()
rows=[]
for c,v in new.items():
    o=f[c].to_numpy(float); diff=v-o
    bad=~np.isclose(o,v,atol=1e-9,equal_nan=True)
    rows.append((c,int(bad.sum()),int(np.isnan(v).sum()),float(np.nanmax(np.abs(diff))),float(np.nanmedian(np.abs(diff[bad]))) if bad.any() else 0))
    print(c,"differ",bad.sum(),"of",len(f),"new-NaN",np.isnan(v).sum(),"max|diff|",round(np.nanmax(np.abs(diff)),4),"median|diff| among differing",rows[-1][4])
    if c=="s3": f["_bad_s3"]=bad; f["_ds3"]=diff
print("test of p0 alone vs s3 consistency in original: max|s3-(p0+p1+p2)|",np.nanmax(np.abs(f.s3-(f.p0+f.p1+f.p2))))
print(f.loc[f._bad_s3,["date","s3","_ds3"]].assign(new=lambda x:x.s3+x._ds3).to_string())
# hourly columns, replicating feat.Context code
rh=pd.read_sql("select dt,precip_mm from rain_hourly",con); rh["dt"]=pd.to_datetime(rh.dt)
rh=rh.set_index("dt").precip_mm.astype(float).fillna(0).asfreq("h").fillna(0)
t0=rh.index[0]; cum=np.concatenate([[0.0],np.cumsum(rh.to_numpy())]); n=len(rh)
mx=rh.rolling(72).max().to_numpy(); wet=np.where(rh.to_numpy()>=0.5,np.arange(n),-1); lastwet=np.maximum.accumulate(wet)
i=((f.ts.dt.floor("h")-t0)/pd.Timedelta(hours=1)).to_numpy(); ok=(i>=168)&(i<n); ii=np.where(ok,i,168).astype(int)
h={}
for wd in (6,24,72,168): h[f"r{wd}"]=np.where(ok,cum[ii]-cum[ii-wd],np.nan)
h["rmax72"]=np.where(ok,mx[ii-1],np.nan)
lw=lastwet[ii-1]; h["hrs_since_rain"]=np.where(ok,np.where(lw>=0,np.minimum(ii-1-lw,1440),1440),np.nan)
for c,v in h.items():
    o=f[c].to_numpy(float); bad=~np.isclose(o,v,atol=1e-6,equal_nan=True)
    print(c,"differ",bad.sum(),"max|diff|",np.nanmax(np.abs(v-o)) if bad.any() else 0)
# other rain-daily columns from rain_context
for c in ("prev14","prev30","days_since_rain","days_since_storm","api_fast","api_slow","wy_cum"):
    v=rc[c].reindex(d).to_numpy(float); o=f[c].to_numpy(float)
    if c=="days_since_rain": v=np.minimum(v,120)
    if c=="days_since_storm": v=np.minimum(v,180)
    bad=~np.isclose(o,v,atol=1e-6,equal_nan=True); print(c,"differ",bad.sum(),"max|diff|",np.nanmax(np.abs(v-o)) if bad.any() else 0)
v=np.log10(rc.last_event_mm.reindex(d).clip(lower=0.5)).to_numpy(); o=f.log_event.to_numpy(float); print("log_event differ",(~np.isclose(o,v,atol=1e-6,equal_nan=True)).sum())
v=rc.wy_pct_normal.reindex(d).clip(upper=400).to_numpy(float); o=f.wy_pct.to_numpy(float); print("wy_pct differ",(~np.isclose(o,v,atol=1e-6,equal_nan=True)).sum())
y=rc.reindex(d-pd.Timedelta(days=1)); v=np.log10(y.flow_idx.clip(lower=0.5)).to_numpy(); o=f.log_flow.to_numpy(float); print("log_flow differ",(~np.isclose(o,v,atol=1e-6,equal_nan=True)).sum())
