"""Check 2: most recent result with and without a publication delay."""
import sqlite3, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
DB='/mnt/user-data/uploads/pacifica-beach-water/data/pacifica.db'
c=sqlite3.connect(DB)
t=pd.read_csv('/mnt/user-data/outputs/review/pooled_reruns_tests.csv',parse_dates=['date'])
# Creek-mouth enterococcus tests by both groups. Surfrider group = BWTF site 'Linda Mar Beach/San Pedro Creek' (205 of its 206 table-matched days agree with table result; 1 is a same-day duplicate)
b=pd.read_sql("select rowid rid,collection_date d, entero r from bwtf_lindamar where \"site name\"='Linda Mar Beach/San Pedro Creek' and entero is not null",c,parse_dates=['d']);b['grp']='surfrider'
ce=pd.read_sql("select rowid rid,SampleDate d,Result r from ceden_raw where StationCode='Linda Mar Beach #5' and Analyte='Enterococcus' and Result is not null",c)
ce['d']=pd.to_datetime(ce.d.str[:10]);ce['grp']='county'
A=pd.concat([b,ce]).sort_values(['d','rid'])
# one result per group per day: first row in database order (reproduces the table's convention, e.g. 2022-10-20)
L=A.groupby(['d','grp'],as_index=False).first()[['d','grp','r']]
L.to_csv('check2_test_list.csv',index=False)
print('tests in list:',len(L),L.grp.value_counts().to_dict())
def recent(row,lo,hi):
    w=L[(L.d>=row.date-pd.Timedelta(days=hi))&(L.d<=row.date-pd.Timedelta(days=lo))]
    if not len(w): return np.nan,np.nan
    x=w[w.d==w.d.max()]
    return x.r.max(),(row.date-w.d.max()).days   # same-day tie across groups -> larger result
def prev_same(row):
    w=L[(L.grp==row.group)&(L.d<row.date)]
    return (w.sort_values('d').r.iloc[-1] if len(w) else np.nan)
t['r_2_14']=[recent(r,2,14)[0] for r in t.itertuples()]
t['age_2_14']=[recent(r,2,14)[1] for r in t.itertuples()]
t['r_1_14']=[recent(r,1,14)[0] for r in t.itertuples()]
t['r_prev_same']=[prev_same(r) for r in t.itertuples()]
e=t.last_result_2to14d_as_written
match=((t.r_2_14==e)|(t.r_2_14.isna()&e.isna()))
print('share matching last_result_2to14d_as_written: %d/448 = %.4f'%(match.sum(),match.mean()))
agm=((t.age_2_14==t.last_result_age_days)|(t.age_2_14.isna()&t.last_result_age_days.isna()))
print('age also matches:',agm.sum())
# same-day cross-group ties (tie rule affects?)
ties=sum(1 for r in t.itertuples() if (lambda w:(w.d==w.d.max()).sum()>1 if len(w) else False)(L[(L.d>=r.date-pd.Timedelta(days=14))&(L.d<=r.date-pd.Timedelta(days=2))]))
print('tests whose most recent day has results from both groups:',ties)
def best_sens_at_fa(p,y,fa_max):
    """Highest share of failures caught by flagging p>=cut with false-alarm share <= fa_max; return (sens,fa,cut)."""
    best=(-1,0,np.nan)
    for cut in np.unique(p):
        f=p>=cut
        fa=f[y==0].mean(); s=f[y==1].mean()
        if fa<=fa_max+1e-12 and (s>best[0] or (s==best[0] and fa<best[1])): best=(s,fa,cut)
    if best[0]<0: best=(0.0,0.0,np.inf)
    return best
rows=[]
for name,col in [('(a) most recent, either group, 1-14 d','r_1_14'),('(b) previous test, same group, any age','r_prev_same'),('check: 2-14 d (as in table)','r_2_14')]:
    d=t[t[col].notna()]; y=d.failed.values; flag=(d[col]>104).values
    sens=flag[y==1].mean(); fa=flag[y==0].mean()
    ms,mfa,cut=best_sens_at_fa(d.base_hidden_year_chance.values,y,fa)
    rows.append(dict(version=name,n_tests=len(d),n_failed=int(y.sum()),n_not_failed=int((y==0).sum()),auc_result_count=roc_auc_score(y,d[col]),
        rule_share_failures_caught=sens,rule_false_alarm_share=fa,rule_flagged_days=int(flag.sum()),rule_false_alarms=int((flag&(y==0)).sum()),
        model_share_failures_caught_at_matched_fa=ms,model_false_alarm_share=mfa,model_cutoff=cut,model_auc_same_tests=roc_auc_score(y,d.base_hidden_year_chance)))
out=pd.DataFrame(rows); out.to_csv('check2_recent_result.csv',index=False)
t[['date','group','result','failed','last_result_2to14d_as_written','r_2_14','r_1_14','r_prev_same']].to_csv('check2_per_test.csv',index=False)
pd.set_option('display.width',250); print(out.T.to_string())
