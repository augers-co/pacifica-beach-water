import pandas as pd, numpy as np, sqlite3
K="County beach (LM5), enterococcus"
o=pd.read_pickle("orig/rule_frames.pkl")[K].sort_values("date").reset_index(drop=True)
n=pd.read_pickle("build/rule_frames.pkl")[K].sort_values("date").reset_index(drop=True)
print("shapes",o.shape,n.shape,"same columns",list(o.columns)==list(n.columns),"same dates",(o.date==n.date).all())
# other frames
P0=pd.read_pickle("orig/rule_frames.pkl");P1=pd.read_pickle("build/rule_frames.pkl")
for k in P0: print(k,P0[k].shape,P1[k].shape)
rows=[]
for c in o.columns:
    a,b=o[c],n[c]
    if a.dtype==object or str(a.dtype).startswith("datetime"): ne=(a!=b)&~(a.isna()&b.isna()); mx=np.nan
    else:
        a=a.astype(float);b=b.astype(float); ne=~np.isclose(a,b,atol=1e-6,rtol=0,equal_nan=True); mx=np.nanmax(np.abs(a-b)) if ne.any() else 0
    rows.append((c,int(ne.sum()),mx))
R=pd.DataFrame(rows,columns=["col","n_diff","max_abs_diff"]); R.to_csv("compare_cols.csv",index=False)
print(R[R.n_diff>0].to_string()); print("identical cols:",(R.n_diff==0).sum(),"of",len(R))
print("identical:",", ".join(R[R.n_diff==0].col))
