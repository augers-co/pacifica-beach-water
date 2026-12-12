"""Check 4: are weather_daily days UTC days or Pacific days? Compare hourly sums (taking the hourly clock as UTC) with the daily record."""
import sqlite3, numpy as np, pandas as pd
c=sqlite3.connect('/mnt/user-data/uploads/pacifica-beach-water/data/pacifica.db')
h=pd.read_sql("select dt,precip_mm from rain_hourly",c)
print('hourly rows',len(h),'first',h.dt.iloc[0],'last',h.dt.iloc[-1],'sample dt strings',h.dt.iloc[:2].tolist(),'| any tz marker in strings:',h.dt.str.contains('Z|\\+|-\\d\\d:\\d\\d$').any(), '| null precip:',h.precip_mm.isna().sum())
h['dt']=pd.to_datetime(h.dt)
print('duplicate hours:',h.dt.duplicated().sum(),'| gaps (hours missing in range):',len(pd.date_range(h.dt.min(),h.dt.max(),freq='h'))-h.dt.nunique())
h=h.set_index('dt').precip_mm
w=pd.read_sql("select date,precip_mm from weather_daily",c,parse_dates=['date']).set_index('date').precip_mm
hu=h.resample('D').sum()
hp=h.tz_localize('UTC').tz_convert('America/Los_Angeles').tz_localize(None).resample('D').sum()
# also: the hourly clock taken as Pacific local time already (then hourly sums by its own date = 'Pacific' reading)
hp_local=hu
res=[]
days=pd.date_range('2022-01-01','2026-12-31')
rows=[]
for nm,s in [('hourly clock read as UTC, summed by UTC date',hu),('hourly clock read as UTC, summed by Pacific date',hp)]:
    j=pd.concat([w.rename('daily'),s.rename('hourly')],axis=1).loc['2022-01-01':].dropna()
    d=(j.daily-j.hourly)
    rows.append(dict(method=nm,days_compared=len(j),days_exact_match=int((d.abs()<1e-6).sum()),days_within_0p1mm=int((d.abs()<=0.1+1e-9).sum()),days_within_0p5mm=int((d.abs()<=0.5).sum()),
                     max_abs_diff_mm=d.abs().max(),mean_abs_diff_mm=d.abs().mean(),total_daily_mm=j.daily.sum(),total_hourly_mm=j.hourly.sum(),
                     corr=j.daily.corr(j.hourly),wet_days_daily=int((j.daily>0).sum()),days_wet_in_one_not_other=int(((j.daily>0)!=(j.hourly>0)).sum())))
    if 'UTC date' in nm: jj=j.assign(diff=d)
out=pd.DataFrame(rows); out.to_csv('check4_rain_clock.csv',index=False)
jj[jj['diff'].abs()>1e-6].to_csv('check4_utc_mismatch_days.csv')
pd.set_option('display.width',250); print(out.T.to_string())
print('hourly range',h.index.min(),h.index.max(),'| daily range',w.index.min(),w.index.max())
print(jj[jj['diff'].abs()>1e-6].head(20))
# by year
j=pd.concat([w.rename('daily'),hu.rename('hourly')],axis=1).loc['2022-01-01':].dropna()
print(j.assign(d=(j.daily-j.hourly).abs()>1e-6).groupby(j.index.year).d.agg(['sum','size']))
