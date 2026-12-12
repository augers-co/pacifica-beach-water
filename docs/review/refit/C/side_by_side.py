import pandas as pd, numpy as np
R={k:pd.read_csv(f"run_{k}/check6_summary.csv") for k in ("orig","new","mixed")}
A={k:pd.read_csv(f"run_{k}/check6_all_rows.csv") for k in ("orig","new","mixed")}
pd.set_option("display.width",250); pd.set_option("display.max_columns",50)
def sel(df,model,split,scope="B",period="2022 onward"):
    return df[(df.scope==scope)&(df.period==period)&(df.model==model)&(df.split==split)].iloc[0]
out=[]
# Table 4 / D2: random 75/25 mean20 and C-2 kept back, strict/original rule fields
for model,label in [("CUR","Current method"),("TWO","Two-input equation"),("MLR","Stepwise"),("BLR","Logistic"),("MLR+bac","Stepwise+bac"),("BLR+bac","Logistic+bac")]:
    row={"model":label}
    for k in R:
        if model=="CUR":
            s=sel(R[k],"TWO","JK-75/25"); row[f"{k}_rand_sens"]=s.cur_sens_kept_mean20; row[f"{k}_rand_spec"]=s.cur_spec_kept_mean20
            c=sel(R[k],"TWO","C-2"); row[f"{k}_c2_sens"]=c.cur_sens_kept; row[f"{k}_c2_spec"]=c.cur_spec_kept
        else:
            s=sel(R[k],model,"JK-75/25"); row[f"{k}_rand_sens"]=s.orig_sens_kept_mean20; row[f"{k}_rand_spec"]=s.orig_spec_kept_mean20
            c=sel(R[k],model,"C-2"); row[f"{k}_c2_sens"]=c.orig_sens_kept; row[f"{k}_c2_spec"]=c.orig_spec_kept
    out.append(row)
T=pd.DataFrame(out); T.round(3).to_csv("table4_D2_side_by_side.csv",index=False); print(T.round(3).to_string())
# D3
rows=[]
for split in ["C-1","C-2","JK-75/25","JK-70/30","JK-60/40"]:
    row={"split":split}
    for k in R:
        s=sel(R[k],"TWO",split); jk=split.startswith("JK")
        sfx="_mean20" if jk else ""
        row[f"{k}_eq_sens"]=s["eased_sens_kept"+sfx]; row[f"{k}_eq_spec"]=s["eased_spec_kept"+sfx]
        row[f"{k}_cur_sens"]=s["cur_sens_kept"+sfx]; row[f"{k}_cur_spec"]=s["cur_spec_kept"+sfx]
        row[f"{k}_pass"]=int(s.eased_passes)
    rows.append(row)
D=pd.DataFrame(rows); D.round(3).to_csv("tableD3_side_by_side.csv",index=False); print(D.round(3).to_string())
# total random passes
for k in R: 
    s=A[k]; m=s[(s.scope=="B")&(s.period=="2022 onward")&(s.model=="TWO")&s.split.str.startswith("JK")]; print(k,"TWO random eased passes",int(m.eased_pass.sum()),"of",len(m))
# any strict pass anywhere
for k in R:
    s=A[k]; print(k,"strict passes anywhere (any row):",int(s.orig_pass_strict.sum()),"of",len(s),"; relaxed",int(s.orig_pass_relaxed.sum()))
    # per-config max strict across any model
    g=s.groupby(["scope","period","model","split"]).orig_pass_strict.sum(); print("   configs with >0 strict:",g[g>0].to_dict())
# eased: all models/scopes/periods summary
sm=pd.concat({k:R[k].set_index(["scope","period","model","split"]).eased_passes for k in R},axis=1); sm["chg"]=(sm.orig!=sm.new)
sm.to_csv("eased_passes_all_configs.csv"); print(sm[sm.chg].to_string()); print("configs changed",sm.chg.sum(),"of",len(sm))
# eased reading across everything: models with passes in C-2 anywhere; >=15 of 20 anywhere
for k in R:
    s=R[k]; print(k,"eased C-2 passes anywhere:",s[(s.split=="C-2")&(s.eased_passes>0)][["scope","period","model"]].values.tolist(),"; JK >=15:",s[s.split.str.startswith("JK")&(s.eased_passes>=15)][["scope","period","model","split","eased_passes"]].values.tolist())
# strict: JK stats on mean20 for B/ii/ TWO for CUR counts
