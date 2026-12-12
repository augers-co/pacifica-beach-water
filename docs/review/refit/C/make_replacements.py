import pandas as pd, csv
P="/mnt/user-data/outputs/site-src/paper/linda-mar-forecast-method.md"
paper=open(P).read()
R={k:pd.read_csv(f"run_{k}/check6_summary.csv") for k in ("orig","new")}
def g(df,model,split): return df[(df.scope=="B")&(df.period=="2022 onward")&(df.model==model)&(df.split==split)].iloc[0]
def pct(x): return f"{round(100*x):d}%"
def d2(x): return f"{round(x,2):.2f}"
rows=[]; n=0
def add(where,old,new,src):
    global n
    if old==new: return
    assert paper.count(old)==1,(old,paper.count(old))
    n+=1; rows.append(dict(id=f"C{n:02d}",where=where,old=old,new=new,source=src))
S3="3.3 The published pass mark"; SD="D.3 The published pass mark"
names={"TWO":"Two-input equation","MLR":"Stepwise","BLR":"Logistic"}
t4={"TWO":"Two-input equation","MLR":"Stepwise linear regression, the study's main kind of model","BLR":"Logistic regression with selected variables"}
d2n={"TWO":"Two-input equation","MLR":"Stepwise regression","BLR":"Logistic, variables chosen by cross-validation","MLR+bac":"Stepwise, with recent bacteria results","BLR+bac":"Logistic, with recent bacteria results"}
def line(k,m):
    a=g(R[k],m,"JK-75/25"); c=g(R[k],m,"C-2")
    return a.orig_sens_kept_mean20,a.orig_spec_kept_mean20,c.orig_sens_kept,c.orig_spec_kept
# validation: old paper strings reproduced from the reproduced old run
for m in t4:
    s,p,_,_=line("orig",m); assert f"| {t4[m]} | {pct(s)} | {pct(1-p)} |" in paper,("T4 old not reproduced",m)
for m in d2n:
    s,p,cs,cp=line("orig",m); assert f"| {d2n[m]} | {d2(s)} / {d2(p)} | {d2(cs)} / {d2(cp)} |" in paper,("D2 old not reproduced",m)
for m in t4:
    so,po,_,_=line("orig",m); sn,pn,_,_=line("new",m)
    add(S3,f"| {t4[m]} | {pct(so)} | {pct(1-po)} |",f"| {t4[m]} | {pct(sn)} | {pct(1-pn)} |",f"table4_D2_side_by_side.csv row '{names[m]}' (new_rand_sens, new_rand_spec; false alarms = 1 - spec)")
for m in d2n:
    so=line("orig",m); sn=line("new",m)
    add(SD,f"| {d2n[m]} | {d2(so[0])} / {d2(so[1])} | {d2(so[2])} / {d2(so[3])} |",f"| {d2n[m]} | {d2(sn[0])} / {d2(sn[1])} | {d2(sn[2])} / {d2(sn[3])} |",f"table4_D2_side_by_side.csv row for {d2n[m]} (new_rand_*, new_c2_*)")
# sentence ranges
def rng(k):
    L=[line(k,m) for m in d2n]; sens=[x[0] for x in L]; fa=[1-x[1] for x in L]
    return pct(min(sens)),pct(max(sens)),pct(min(fa)),pct(max(fa))
o=rng("orig"); nw=rng("new"); print(o,nw)
assert f"catch {o[0]} to {o[1]} of failures and raise false alarms on {o[2]} to {o[3]} of passing tests" in paper
add(SD,f"catch {o[0]} to {o[1]} of failures and raise false alarms on {o[2]} to {o[3]} of passing tests",f"catch {nw[0]} to {nw[1]} of failures and raise false alarms on {nw[2]} to {nw[3]} of passing tests","table4_D2_side_by_side.csv, new_rand_sens and new_rand_spec, five model rows")
# D3
lab={"C-1":"Last year (2026) kept back","C-2":"Last two years (2025-26) kept back","JK-75/25":"Random 75/25, 20 times","JK-70/30":"Random 70/30, 20 times","JK-60/40":"Random 60/40, 20 times"}
for sp in lab:
    x="_mean20" if sp.startswith("JK") else ""
    def fmt(k):
        s=g(R[k],"TWO",sp); return (f"| {lab[sp]} | {d2(s['eased_sens_kept'+x])} / {d2(s['eased_spec_kept'+x])} | {d2(s['cur_sens_kept'+x])} / {d2(s['cur_spec_kept'+x])} |", int(s.eased_passes))
    (so,po),(sn,pn)=fmt("orig"),fmt("new")
    # find actual paper row prefix
    import re
    m=re.search(r"^\| "+re.escape(lab[sp])+r" \|.*$",paper,re.M); full=m.group(0)
    if sp.startswith("JK"):
        newfull=f"{sn} {pn} of 20 |"
    else:
        newfull=f"{sn} {'Yes' if pn else 'No'} |"
    # keep paper's old cells where my new differs only from old by rounding of an unchanged figure
    oldcells=full.split("|"); newcells=newfull.split("|")
    out=[oldcells[0]]
    for i in range(1,len(oldcells)-1):
        # compare reproduced old with new; if reproduced old == new cell keep paper's cell
        ro=(so+f" {po} of 20 |" if sp.startswith("JK") else so+f" {'Yes' if po else 'No'} |").split("|")
        out.append(oldcells[i] if ro[i]==newcells[i] else newcells[i])
    out.append(oldcells[-1])
    add(SD,full,"|".join(out),f"tableD3_side_by_side.csv row {sp} (eased_*_kept, passes)")
# sentence 3.3
so=g(R["orig"],"TWO","JK-75/25"); sn=g(R["new"],"TWO","JK-75/25")
old=f"it caught {pct(so.eased_sens_kept_mean20)} of failures, against {pct(so.cur_sens_kept_mean20)}"
assert old in paper, old
add(S3,old,f"it caught {pct(sn.eased_sens_kept_mean20)} of failures, against {pct(sn.cur_sens_kept_mean20)}","tableD3_side_by_side.csv row JK-75/25 (new_eq_sens, new_cur_sens)")
pd.DataFrame(rows).to_csv("replacements.csv",index=False,quoting=csv.QUOTE_ALL)
print(pd.DataFrame(rows)[["id","old","new"]].to_string())
