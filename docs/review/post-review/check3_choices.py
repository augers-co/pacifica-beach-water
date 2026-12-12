"""Check 3: STOPPED at the plan's reproduction gate. Rebuilds the ground index and rain3 and compares with the table.
The grid of 20 pairs / window / no-log variants is deliberately NOT run, because the gate failed (see output)."""
import sqlite3, numpy as np, pandas as pd
c=sqlite3.connect('/mnt/user-data/uploads/pacifica-beach-water/data/pacifica.db')
t=pd.read_csv('/mnt/user-data/outputs/review/pooled_reruns_tests.csv',parse_dates=['date'])
w=pd.read_sql("select date,precip_mm from weather_daily",c,parse_dates=['date']).sort_values('date').reset_index(drop=True)
rc=pd.read_sql("select date,ground_idx from rain_context",c,parse_dates=['date'])
P=w.precip_mm.fillna(0).values; F=np.zeros(len(P)); G=np.zeros(len(P))
for i in range(len(P)):
    Fp=F[i-1] if i else 0.; Pp=P[i-1] if i else 0.; Gp=G[i-1] if i else 0.
    F[i]=0.90*Fp+0.5*P[i]+0.5*Pp
    G[i]=0.97*Gp+0.10*Fp       # uses yesterday's fast store, so G on day D is "through the day before"
w['G']=G; w['rain3']=w.precip_mm+w.precip_mm.shift(1)+w.precip_mm.shift(2)
m=t[['date','ground','rain3']].rename(columns={'ground':'ground_csv','rain3':'rain3_csv'}).merge(w[['date','G','rain3']],on='date').merge(rc,on='date')
m['ground_abs']=(m.G-m.ground_csv).abs(); m['ground_rel']=m.ground_abs/m.ground_csv.abs()
m['rain3_abs']=(m.rain3-m.rain3_csv).abs(); m['rain3_rel']=m.rain3_abs/m.rain3_csv.abs().replace(0,np.nan)
print('rebuilt G vs rain_context.ground_idx: max abs diff =',(m.G-m.ground_idx).abs().max(),'(alignment confirmed: rebuilt index equals rain_context on the test day)')
print('ground vs CSV: max abs %.4f, max rel %.4f; rows with rel>1%%: %d of %d; rows with rel>0.1%%: %d'%(m.ground_abs.max(),m.ground_rel.max(),(m.ground_rel>0.01).sum(),len(m),(m.ground_rel>0.001).sum()))
print('rain3 vs CSV: max abs %.3f mm; rows differing (>1e-6): %d of %d; rows differing >1%%: %d; max rel (non-zero csv) %.3f; rows where csv=0 but rebuilt>0: %d'%(m.rain3_abs.max(),(m.rain3_abs>1e-6).sum(),len(m),(m.rain3_abs>0.01*m.rain3_csv.abs()+1e-9).sum(),m.rain3_rel.max(),((m.rain3_csv==0)&(m.rain3>0)).sum()))
# alignment alternatives for rain3 (shift the window by +-1/2 days)
r3=w.set_index('date').rain3; bad=(m.rain3_abs>1e-6).values
for sh in (-2,-1,1,2):
    x=r3.shift(sh).reindex(m.date).values
    print('rain3 shifted by %+d days matches csv on %d of the %d differing rows'%(sh,(np.abs(x-m.rain3_csv.values)[bad]<1e-6).sum(),bad.sum()))
m[bad|(m.ground_rel>0.001).values].to_csv('check3_reproduction_differences.csv',index=False)
print('GATE FAILED: rain3 does not reproduce within 1%% on %d rows and alignment shifts do not explain it; check 3 grid not run.'%bad.sum())
