"""Check 1: ranking score (AUC) year by year, from stored cross-validated chances; plus reproduction of the CV fit."""
import sqlite3, numpy as np, pandas as pd, statsmodels.api as sm
from sklearn.metrics import roc_auc_score
t=pd.read_csv('/mnt/user-data/outputs/review/pooled_reruns_tests.csv',parse_dates=['date'])
t['yr']=t.date.dt.year
# reproduction of the cross-validated chances with the table's own rain3/ground
X=lambda d: sm.add_constant(np.c_[np.log1p(d.rain3),np.log10(np.maximum(d.ground,1))],has_constant='add')
pr=np.zeros(len(t))
for y in range(2022,2027):
    te=(t.yr==y).values
    pr[te]=sm.Logit(t.failed[~te],X(t[~te])).fit(disp=0).predict(X(t[te]))
print('CV reproduction: max |mine - base_hidden_year_chance| =',np.abs(pr-t.base_hidden_year_chance).max())
print('pooled AUC failed (stored chances) = %.4f ; (my refit) = %.4f'%(roc_auc_score(t.failed,t.base_hidden_year_chance),roc_auc_score(t.failed,pr)))
def row(lbl,d):
    r=dict(subset=lbl,n_tests=len(d),n_failed=int(d.failed.sum()),n_far_over=int(d.far_over.sum()))
    for k in ('failed','far_over'):
        r['auc_'+k]=roc_auc_score(d[k],d.base_hidden_year_chance) if 0<d[k].sum()<len(d) else np.nan
    return r
rows=[row(str(y),t[t.yr==y]) for y in range(2022,2027)]
out=pd.DataFrame(rows)
mean=dict(subset='mean of five yearly scores',n_tests=len(t),n_failed=int(t.failed.sum()),n_far_over=int(t.far_over.sum()),
          auc_failed=out.auc_failed.mean(),auc_far_over=out.auc_far_over.mean())
more=[row('pooled all',t),row('pooled rain3 < 1 mm',t[t.rain3<1]),row('pooled rain3 >= 1 mm',t[t.rain3>=1])]
out=pd.concat([out,pd.DataFrame([mean]),pd.DataFrame(more)],ignore_index=True)
out.to_csv('check1_per_year.csv',index=False)
print(out.to_string())
