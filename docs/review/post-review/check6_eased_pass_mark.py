"""Check 6: copy of searcy_recipe.py (earlier pass-mark run) edited ONLY as the plan lists:
 (1) adds the study's eased rule (tuning: max sensitivity s.t. build specificity >= current method's build specificity; pass: sens>0.30, sens>=cur+0.10, spec>=cur on build AND kept-back rows);
 (2) the original rule is still computed from the same fits (tuned with spec>0.85, strict pass) as the unchanged recomputation;
 (3) worker count 2; scopes A and B only (extra A0 variant dropped); data folder path; CSV output.
Run:  python3 -I check6_eased_pass_mark.py > check6_run.log"""
import os
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
import sys
import warnings
from collections import Counter, defaultdict
from multiprocessing import get_context

import numpy as np
import pandas as pd
from scipy import stats

warnings.filterwarnings("ignore")
HERE = "/mnt/user-data/uploads/pacifica-beach-water/data/session-backup-2026-11-19/forecast_lab"   # rule_frames.pkl lives here
OUT = os.path.dirname(os.path.abspath(__file__))
LIM = 104.0
SPEC_MIN = 0.85
NSEEDS = 20
KEY = "County beach (LM5), enterococcus"

DEVIATIONS = """DEVIATIONS / CHOICES (things the paper does not pin down, or that the data forced):
 D1 'Season' = calendar year. Last season = 2026 (partial: data end Oct 2026); last two = 2025+2026. In scope A the season is Apr-Oct of that year.
 D2 Missing values: a candidate column with >20% missing inside the scope-window subset is dropped (coal_* bacteria, which are 80% empty);
    remaining gaps are filled with the CALIBRATION-set median (same fill applied to validation rows). Paper does not say.
 D3 Log transform: raw rain totals (r6 r24 r72 r168 rmax72 prev14 prev30 wy_cum p0 p1 p2 s3 gr_prev1/3/7/14/30), zeros -> 0.005, log10; renamed L_<name>.
    No raw flow columns exist (flow columns are already log10 or indices); api_*, log_*, donor_*, pf_*, spill_gal*, since*, days_since_*, wy_pct left as is.
 D4 'Recent bacteria' = self_*, creek_*, surf_*, coal_*, beachec_* (as instructed) PLUS reg_* (other county stations' bacteria z-scores) and lag_roll
    (this beach's own posted tests 4-10 weeks back): both are bacteria results, so they are held out of the no-bacteria runs.
 D5 Stepwise: forward step adds the lowest-p candidate (partial F) if p<0.05; backward step removes the highest-p member if p>0.10; repeat to convergence.
    VIF rule: while any VIF>5, remove, among the variables with VIF>5, the one that entered last; no re-selection afterwards.
 D6 Tuning: PM (MLR) or threshold (BLR/2-input) chosen on calibration rows to maximise sensitivity subject to specificity > 0.85 (strict). Among equal
    sensitivities the highest specificity (smallest k) is taken; the cut is placed midway between neighbouring scores. 'Current method' is a fixed binary rule: nothing to tune.
 D7 BLR: |r|>0.75 filter (absolute value); forward selection stops when the 5-fold stratified CV AUC (mean of fold AUCs, fixed fold seed) improves by <0.001
    or 15 variables are reached (my stopping rule). Logistic fit has a tiny ridge (1e-2 on standardised inputs) for numerical stability only.
    If a calibration set has <10 exceedances or <10 compliant days the BLR/2-input fit is skipped-as-intercept-only (flagged).
 D8 JK splits are simple random row splits (not stratified). Fixed seed = 0 shown as its own row; 'mean20' = mean over seeds 0..19 (seed 0 included).
 D9 'Current method' = the previous test in the FULL 573-row record (before any scope filter), post if >104. First test of the record is taken as compliant.
    Its AUC (not in the paper) uses the previous log10 result as score.
 D10 Relaxed criterion = sensitivity >= current method's sensitivity AND specificity > 0.85, on calibration and validation (my reading of 'at least matches').
     Strict = sens>0.30 AND sens >= current+0.10 AND spec>0.85 on both. The current method is compared on the same rows as the model.
 D11 Scope A0 (rain exclusion = any rain, s3>0.25 mm) run as an extra variant. 'Rain day' exclusion uses s3 (p0+p1+p2 gauge/ERA daily rain mm).
 D12 Two-input model uses ln(1+s3) with the raw s3 (not the 0.005 log), and log_ground.
 D13 Metrics on validation sets that contain no exceedance / no compliant day are NaN and count as fail.
NEW IN THIS RUN (check 6 of the post-review plan; everything above is kept):
 N1 Eased rule (Searcy 2018 pp.635-637 as read in the plan): tuning on build rows = highest sensitivity subject to build specificity >= the current method's build
    specificity (>=, not strict; ties -> highest specificity, cut midway, as D6); cut then fixed for kept-back rows. Pass = sens>0.30 and sens>=cur+0.10 and spec>=cur spec,
    each on build rows AND kept-back rows, current method on the same rows. NaN metrics -> fail (D13). Tolerance 1e-12 on the >= comparisons.
 N2 The original (spec>0.85 tuning, strict pass) rule is recomputed from the same fitted scores for the unchanged-rule recomputation. The 'relaxed' D10 variant is still printed.
 N3 Scope A0 (extra variant in the earlier run) is NOT run: the plan lists only scopes A and B. Worker count 2 (was 9).
 N4 Same fitted models serve both rules (fitting does not depend on the tuning rule), so selected variables are identical across the two rules.
"""

ID_COLS = {"date", "ts", "value", "logc", "hour_known", "exceed", "serious"}
RAWLOG = ["r6", "r24", "r72", "r168", "rmax72", "prev14", "prev30", "wy_cum", "p0", "p1", "p2", "s3",
          "gr_prev1", "gr_prev3", "gr_prev7", "gr_prev14", "gr_prev30"]
BAC_PREFIX = ("self_", "creek_", "surf_", "coal_", "beachec_", "reg_")
BAC_EXACT = {"lag_roll"}


def is_bac(c):
    return c.startswith(BAC_PREFIX) or c in BAC_EXACT


def group(c):
    c0 = c[2:] if c.startswith("L_") else c
    if is_bac(c0):
        return "recent bacteria"
    if c0.startswith("tide_") or c0 in ("hrs_since_high", "hrs_since_low", "last_low_h"):
        return "tide"
    if c0.startswith("wv_"):
        return "wave"
    if c0.startswith("solar") or c0.startswith("sky"):
        return "sun/sky"
    if c0 in ("temp7", "temp3", "tmax1", "sea_temp24", "sea_temp_7d"):
        return "temperature"
    if c0 in ("log_flow", "log_ground", "gr_log_flow", "gr_log_ground") or c0.startswith("donor_"):
        return "flow/ground"
    if c0 in ("doy_sin", "doy_cos", "trend", "month", "hour", "dow", "weekend"):
        return "season/calendar"
    if c0.startswith(("spill", "days_since_spill", "pf_", "pfl_")):
        return "sewage (spill, plant flow)"
    return "rain"


# ------------------------------------------------------------------ numerics
def auc(s, y):
    s, y = np.asarray(s, float), np.asarray(y, bool)
    if y.sum() == 0 or (~y).sum() == 0:
        return np.nan
    rk = stats.rankdata(s)
    return (rk[y].sum() - y.sum() * (y.sum() + 1) / 2) / (y.sum() * (~y).sum())


def sens_spec(post, y):
    y = np.asarray(y, bool)
    post = np.asarray(post, bool)
    s = post[y].mean() if y.sum() else np.nan
    p = (~post[~y]).mean() if (~y).sum() else np.nan
    return s, p


def tune(score, y, floor=None):
    """Largest sensitivity with spec > SPEC_MIN (or, if floor is given, spec >= floor); returns cut so that post = score > cut."""
    score = np.asarray(score, float)
    y = np.asarray(y, bool)
    n = len(score)
    o = np.argsort(-score, kind="stable")
    s, yy = score[o], y[o]
    tp = np.r_[0, np.cumsum(yy)]
    fp = np.r_[0, np.cumsum(~yy)]
    npos, nneg = max(y.sum(), 1), max((~y).sum(), 1)
    sens, spec = tp / npos, 1 - fp / nneg
    valid = np.ones(n + 1, bool)
    valid[1:n] = s[:-1] > s[1:]           # only cut between distinct scores
    ok = valid & ((spec > SPEC_MIN) if floor is None else (spec >= floor - 1e-12))
    best = sens[ok].max()
    k = np.where(ok & (sens >= best - 1e-12))[0].min()
    if k == 0:
        cut = s[0] + 0.5
    elif k == n:
        cut = s[-1] - 0.5
    else:
        cut = 0.5 * (s[k - 1] + s[k])
    return cut


def zfit(Xcal):
    mu = Xcal.mean(0)
    sd = Xcal.std(0)
    return mu, sd


def ols_beta(A, y):
    return np.linalg.lstsq(A, y, rcond=None)[0]


def stepwise(Z, y, pin=0.05, pout=0.10):
    """Z standardised cal matrix (n x p). Returns ordered list of column indices."""
    n, p = Z.shape
    sel = []
    for _ in range(300):
        changed = False
        D = np.c_[np.ones(n), Z[:, sel]]
        Q, _r = np.linalg.qr(D)
        e = y - Q @ (Q.T @ y)
        rss = e @ e
        R = Z - Q @ (Q.T @ Z)
        rr = (R * R).sum(0)
        ok = rr > 1e-8 * (Z * Z).sum(0)
        ok[sel] = False
        dfres = n - D.shape[1] - 1
        if ok.any() and dfres > 0:
            red = np.zeros(p)
            red[ok] = (R[:, ok].T @ e) ** 2 / rr[ok]
            rss_new = np.maximum(rss - red, 1e-12)
            F = red / (rss_new / dfres)
            pv = np.where(ok, stats.f.sf(F, 1, dfres), 1.0)
            j = int(np.argmin(pv))
            if pv[j] < pin:
                sel.append(j)
                changed = True
        if sel:
            D = np.c_[np.ones(n), Z[:, sel]]
            b = ols_beta(D, y)
            res = y - D @ b
            dfr = n - D.shape[1]
            if dfr > 0:
                s2 = res @ res / dfr
                cov = s2 * np.linalg.pinv(D.T @ D)
                t = b[1:] / np.sqrt(np.maximum(np.diag(cov)[1:], 1e-30))
                pvals = 2 * stats.t.sf(np.abs(t), dfr)
                w = int(np.argmax(pvals))
                if pvals[w] > pout:
                    sel.pop(w)
                    changed = True
        if not changed:
            break
    return sel


def vif(Z, sel):
    out = []
    for a, j in enumerate(sel):
        others = [k for k in sel if k != j]
        if not others:
            out.append(1.0)
            continue
        D = np.c_[np.ones(len(Z)), Z[:, others]]
        b = ols_beta(D, Z[:, j])
        r = Z[:, j] - D @ b
        r2 = 1 - (r @ r) / max(((Z[:, j] - Z[:, j].mean()) ** 2).sum(), 1e-12)
        out.append(1 / max(1 - r2, 1e-9))
    return np.array(out)


def fit_mlr(Z, y):
    sel = stepwise(Z, y)
    n_step = len(sel)
    while sel:
        v = vif(Z, sel)
        bad = [i for i in range(len(sel)) if v[i] > 5]
        if not bad:
            break
        sel.pop(max(bad))             # sel is in entry order: highest index entered last
    D = np.c_[np.ones(len(Z)), Z[:, sel]]
    b = ols_beta(D, y)
    res = y - D @ b
    r2 = 1 - (res @ res) / ((y - y.mean()) ** 2).sum()
    return sel, b, r2, n_step


def logit(X, y, lam=1e-2, it=30):
    n, p = X.shape
    A = np.c_[np.ones(n), X]
    b = np.zeros(p + 1)
    R = lam * np.eye(p + 1)
    R[0, 0] = 0
    for _ in range(it):
        mu = 1 / (1 + np.exp(-np.clip(A @ b, -30, 30)))
        w = mu * (1 - mu) + 1e-9
        g = A.T @ (y - mu) - R @ b
        H = (A * w[:, None]).T @ A + R
        st = np.linalg.solve(H, g)
        st = np.clip(st, -5, 5)
        b += st
        if np.abs(st).max() < 1e-6:
            break
    return b


def lin(b, X):
    return b[0] + X @ b[1:]


def cv_auc(Z, y, cols, folds):
    a = []
    for tr, te in folds:
        b = logit(Z[tr][:, cols], y[tr].astype(float))
        v = auc(lin(b, Z[te][:, cols]), y[te])
        if not np.isnan(v):
            a.append(v)
    return np.mean(a) if a else 0.5


def fit_blr(Z, y, ycont, rng_seed=0):
    n, p = Z.shape
    C = np.corrcoef(Z.T)
    cy = np.array([abs(np.corrcoef(Z[:, j], ycont)[0, 1]) for j in range(p)])
    alive = np.ones(p, bool)
    iu = np.argwhere(np.triu(np.abs(C) > 0.75, 1))
    iu = iu[np.argsort(-np.abs(C[iu[:, 0], iu[:, 1]]))]
    for i, j in iu:
        if alive[i] and alive[j]:
            alive[i if cy[i] < cy[j] else j] = False
    cand = list(np.where(alive)[0])
    nf = int(min(5, y.sum(), (~y).sum()))
    rng = np.random.default_rng(rng_seed)
    fold_id = np.zeros(n, int)
    for cls in (True, False):
        idx = np.where(y == cls)[0]
        rng.shuffle(idx)
        fold_id[idx] = np.arange(len(idx)) % nf
    folds = [(np.where(fold_id != f)[0], np.where(fold_id == f)[0]) for f in range(nf)]
    sel, cur = [], 0.5
    yf = y.astype(float)
    while len(sel) < 15:
        best, bj = cur, None
        for j in cand:
            if j in sel:
                continue
            a = cv_auc(Z, y, sel + [j], folds)
            if a > best + 1e-9:
                best, bj = a, j
        if bj is None or best < cur + 0.001:
            break
        sel.append(bj)
        cur = best
    if sel:
        b = logit(Z[:, sel], yf)
    else:
        b = np.array([np.log(y.mean() / (1 - y.mean())) if 0 < y.mean() < 1 else 0.0])
    return sel, b, cur, len(cand)


# ------------------------------------------------------------------ data
def load():
    f = pd.read_pickle(os.path.join(HERE, "rule_frames.pkl"))[KEY].copy()
    f = f.sort_values("date").reset_index(drop=True)
    f["cur"] = (f.value.shift(1) > LIM).fillna(False).to_numpy()
    f["prev_logc"] = f.logc.shift(1).fillna(f.logc.min())
    f["s3raw"] = f.s3
    cols = [c for c in f.columns if c not in ID_COLS and c not in ("cur", "prev_logc", "s3raw")]
    for c in RAWLOG:
        f["L_" + c] = np.log10(np.where(f[c] <= 0, 0.005, f[c]))
    cols = [("L_" + c if c in RAWLOG else c) for c in cols]
    return f, cols


SCOPES = {
    "A": lambda f: f[(f.month.between(4, 10)) & (f.s3raw < 2.5)],
    "A0": lambda f: f[(f.month.between(4, 10)) & (f.s3raw <= 0.25)],
    "B": lambda f: f,
}
WINDOWS = {"i": lambda f: f, "ii": lambda f: f[f.date.dt.year >= 2022]}
REQUIRED = [("A", "i"), ("A", "ii"), ("B", "i"), ("B", "ii")]
EXTRA = []
DATA = {}
EASE_FLOOR = [None]   # set per task: current method's build-row specificity


def build(scope, win):
    f, cols = FULL
    d = WINDOWS[win](SCOPES[scope](f)).reset_index(drop=True)
    X = d[cols]
    miss = X.isna().mean()
    keep = [c for c in cols if miss[c] <= 0.20 and X[c].nunique() > 1]
    dropped = [c for c in cols if c not in keep]
    return dict(d=d, cols=keep, dropped=dropped, year=d.date.dt.year.to_numpy(), y=d.exceed.to_numpy(bool),
                ylog=d.logc.to_numpy(), cur=d.cur.to_numpy(bool), prev=d.prev_logc.to_numpy(),
                X=d[keep].to_numpy(float), s3=d.s3raw.to_numpy(float), gnd=d.log_ground.to_numpy(float))


def split(D, pname, seed):
    n = len(D["y"])
    yr = D["year"]
    last = yr.max()
    if pname == "C-1":
        v = yr == last
    elif pname == "C-2":
        v = yr >= last - 1
    else:
        frac = {"JK-75/25": 0.75, "JK-70/30": 0.70, "JK-60/40": 0.60}[pname]
        perm = np.random.default_rng(seed).permutation(n)
        v = np.ones(n, bool)
        v[perm[: int(round(frac * n))]] = False
    return np.where(~v)[0], np.where(v)[0]


def score_model(tag, sc_cal, sc_val, ycal, yval, ccal, cval, extra):
    """sc_*: continuous scores (higher = more likely post). Tuned on cal. ccal = current method's build specificity (eased floor)."""
    cut = tune(sc_cal, ycal)
    cs, cp = sens_spec(sc_cal > cut, ycal)
    vs, vp = sens_spec(sc_val > cut, yval)
    r = dict(model=tag, cs=cs, cp=cp, vs=vs, vp=vp, vauc=auc(sc_val, yval), cut=cut)
    ecut = tune(sc_cal, ycal, floor=EASE_FLOOR[0])
    es, ep = sens_spec(sc_cal > ecut, ycal)
    evs, evp = sens_spec(sc_val > ecut, yval)
    r.update(ecs=es, ecp=ep, evs=evs, evp=evp, ecut=ecut)
    r.update(extra)
    return r


def run_task(task):
    key, pname, seed = task
    D = DATA[key]
    ci, vi = split(D, pname, seed)
    y, ylog, cols = D["y"], D["ylog"], D["cols"]
    ycal, yval = y[ci], y[vi]
    ccs, ccp = sens_spec(D["cur"][ci], ycal)
    EASE_FLOOR[0] = ccp
    cvs, cvp = sens_spec(D["cur"][vi], yval)
    out = dict(task=task, ncal=len(ci), nval=len(vi), pcal=int(ycal.sum()), pval=int(yval.sum()),
               cur=dict(model="CUR", cs=ccs, cp=ccp, vs=cvs, vp=cvp, vauc=auc(D["prev"][vi], yval), cut=np.nan, sel=[], r2=np.nan),
               models=[])
    X = D["X"]
    med = np.nanmedian(X[ci], axis=0)
    Xf = np.where(np.isnan(X), med, X)
    # two-input model
    two = np.c_[np.log(1 + D["s3"]), D["gnd"]]
    two = np.where(np.isnan(two), np.nanmedian(two[ci], axis=0), two)
    mu, sd = zfit(two[ci])
    Tz = (two - mu) / sd
    okfit = ycal.sum() >= 10 and (~ycal).sum() >= 10
    if okfit:
        b = logit(Tz[ci], ycal.astype(float))
        r = score_model("TWO", lin(b, Tz[ci]), lin(b, Tz[vi]), ycal, yval, None, None, dict(sel=["ln(1+s3)", "log_ground"], r2=np.nan, coef=b.tolist()))
    else:
        r = dict(model="TWO", cs=np.nan, cp=np.nan, vs=np.nan, vp=np.nan, vauc=np.nan, cut=np.nan, sel=[], r2=np.nan, skipped=True)
    out["two"] = r
    for bac in (False, True):
        use = [i for i, c in enumerate(cols) if bac or not is_bac(c[2:] if c.startswith("L_") else c)]
        Xu = Xf[:, use]
        nm = [cols[i] for i in use]
        mu, sd = zfit(Xu[ci])
        sdd = np.where(sd > 1e-12, sd, 1)
        good = sd > 1e-12
        Z = (Xu - mu) / sdd
        Z = Z[:, good]
        nm = [n for n, g in zip(nm, good) if g]
        tag = "+bac" if bac else ""
        if not okfit:
            out["models"] += [dict(model="MLR" + tag, cs=np.nan, cp=np.nan, vs=np.nan, vp=np.nan, vauc=np.nan, cut=np.nan, sel=[], r2=np.nan, skipped=True),
                              dict(model="BLR" + tag, cs=np.nan, cp=np.nan, vs=np.nan, vp=np.nan, vauc=np.nan, cut=np.nan, sel=[], r2=np.nan, skipped=True)]
            continue
        # MLR-T
        sel, b, r2, nstep = fit_mlr(Z[ci], ylog[ci])
        pc = np.c_[np.ones(len(ci)), Z[ci][:, sel]] @ b
        pv = np.c_[np.ones(len(vi)), Z[vi][:, sel]] @ b
        r = score_model("MLR" + tag, pc, pv, ycal, yval, None, None,
                        dict(sel=[nm[j] for j in sel], r2=r2, nstep=nstep))
        r["PM"] = LIM / 10 ** r["cut"]; r["ePM"] = LIM / 10 ** r["ecut"]
        out["models"].append(r)
        # BLR-T
        sel, b, cva, ncand = fit_blr(Z[ci], ycal, ylog[ci])
        if sel:
            sc, sv = lin(b, Z[ci][:, sel]), lin(b, Z[vi][:, sel])
        else:
            sc, sv = np.full(len(ci), b[0]), np.full(len(vi), b[0])
        r = score_model("BLR" + tag, sc, sv, ycal, yval, None, None, dict(sel=[nm[j] for j in sel], r2=np.nan, cvauc=cva, ncand=ncand))
        r["thr"] = 1 / (1 + np.exp(-r["cut"]))
        out["models"].append(r)
    return out


# ------------------------------------------------------------------ reporting
def passes(r, cur, part_cal=None):
    cs, cp, vs, vp = r["cs"], r["cp"], r["vs"], r["vp"]
    if any(np.isnan(x) for x in (cs, cp, vs, vp)):
        return False, False
    strict = (cs > 0.30 and vs > 0.30 and cs >= cur["cs"] + 0.10 - 1e-12 and vs >= cur["vs"] + 0.10 - 1e-12 and cp > SPEC_MIN and vp > SPEC_MIN)
    relax = (cs >= cur["cs"] - 1e-12 and vs >= cur["vs"] - 1e-12 and cp > SPEC_MIN and vp > SPEC_MIN)
    return bool(strict), bool(relax)


def passes_eased(r, cur):
    cs, cp, vs, vp = r.get("ecs", np.nan), r.get("ecp", np.nan), r.get("evs", np.nan), r.get("evp", np.nan)
    if any(np.isnan(x) for x in (cs, cp, vs, vp)):
        return False
    return bool(cs > 0.30 and vs > 0.30 and cs >= cur["cs"] + 0.10 - 1e-12 and vs >= cur["vs"] + 0.10 - 1e-12
                and cp >= cur["cp"] - 1e-12 and vp >= cur["vp"] - 1e-12)


def f2(x):
    return "  nan" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.2f}"


def tstr(m, name):
    if name == "CUR" or m.get("skipped"):
        return "-"
    if name[:3] == "MLR":
        return "%.2f" % m["PM"]
    c = m["cut"]
    return "%.2f" % (1 / (1 + np.exp(-c))) if not np.isnan(c) else "nan"


def short(v):
    return ", ".join(v) if v else "(none)"


PARTS = ["C-1", "C-2", "JK-75/25", "JK-70/30", "JK-60/40"]
MODELS = ["CUR", "TWO", "MLR", "BLR", "MLR+bac", "BLR+bac"]


def getm(res, name):
    if name == "CUR":
        return res["cur"]
    if name == "TWO":
        return res["two"]
    for m in res["models"]:
        if m["model"] == name:
            return m
    raise KeyError(name)


def report(key, results):
    scope, win = key
    D = DATA[key]
    d = D["d"]
    print("=" * 150)
    print(f"SCOPE {scope}  WINDOW {win}:  n tests = {len(d)}, exceedances = {int(D['y'].sum())}, rate = {D['y'].mean():.3f}, "
          f"years {d.date.dt.year.min()}-{d.date.dt.year.max()}")
    print(f"  per-year n/rate: " + ", ".join(f"{y}:{n}/{r:.2f}" for y, n, r in
          d.groupby(d.date.dt.year).exceed.agg(["size", "mean"]).reset_index().itertuples(index=False)))
    print(f"  candidate columns kept {len(D['cols'])}; dropped (>20% missing or constant): {', '.join(D['dropped'])}")
    by = defaultdict(list)
    for r in results:
        by[(r["task"][1])].append(r)
    for p in PARTS:
        r0 = by[p][0]
        print(f"  {p:9s}: cal n={r0['ncal']} (exceed {r0['pcal']}), val n={r0['nval']} (exceed {r0['pval']})   [JK seed-0 sizes shown]")
    hdr = f"{'model':8s} {'partition':14s} {'nv':>4s} {'PM/thr':>7s} | {'calSens':>7s} {'calSpec':>7s} | {'valSens':>7s} {'valSpec':>7s} {'valAUC':>6s} | {'strict':>6s} {'relax':>6s} | variables"
    print(hdr)
    print("-" * 150)
    for mname in MODELS:
        for p in PARTS:
            rs = by[p]
            if p.startswith("JK"):
                rs0 = [r for r in rs if r["task"][2] == 0][0]
                m0, c0 = getm(rs0, mname), rs0["cur"]
                st, rl = passes(m0, c0)
                print(f"{mname:8s} {p + ' seed0':14s} {len(m0['sel']):4d} {tstr(m0, mname):>7s} | {f2(m0['cs']):>7s} {f2(m0['cp']):>7s} | {f2(m0['vs']):>7s} {f2(m0['vp']):>7s} {f2(m0['vauc']):>6s} | {'Y' if st else 'n':>6s} {'Y' if rl else 'n':>6s} | {short(m0['sel'])}")
                ms = [getm(r, mname) for r in rs]
                cs_ = [passes(getm(r, mname), r["cur"]) for r in rs]
                mean = lambda k: np.nanmean([m[k] for m in ms])
                cnt = Counter(v for m in ms for v in m["sel"])
                top = ", ".join(f"{v}({c})" for v, c in cnt.most_common(4))
                print(f"{mname:8s} {p + ' mean20':14s} {np.mean([len(m['sel']) for m in ms]):4.1f} {'':>7s} | {mean('cs'):7.2f} {mean('cp'):7.2f} | {mean('vs'):7.2f} {mean('vp'):7.2f} {mean('vauc'):6.2f} | "
                      f"{sum(s for s, _ in cs_):>3d}/{len(rs):<2d} {sum(r_ for _, r_ in cs_):>3d}/{len(rs):<2d} | most picked: {top}")
            else:
                r = rs[0]
                m, c = getm(r, mname), r["cur"]
                st, rl = passes(m, c)
                print(f"{mname:8s} {p:14s} {len(m['sel']):4d} {tstr(m, mname):>7s} | {f2(m['cs']):>7s} {f2(m['cp']):>7s} | {f2(m['vs']):>7s} {f2(m['vp']):>7s} {f2(m['vauc']):>6s} | "
                      f"{('Y' if st else 'n') if mname != 'CUR' else '-':>6s} {('Y' if rl else 'n') if mname != 'CUR' else '-':>6s} | {short(m['sel'])}")
        print()
    # MLR R2
    for mname in ("MLR", "MLR+bac"):
        r2 = [getm(r, mname)["r2"] for r in results]
        r2 = [x for x in r2 if not np.isnan(x)]
        r2n = [x for x in r2]
        c1 = [getm(r, mname)["r2"] for r in results if r["task"][1] in ("C-1", "C-2")]
        print(f"  R2 of {mname} on calibration data: C-1 {c1[0]:.2f}, C-2 {c1[1]:.2f}; all runs median {np.median(r2n):.2f}, range {min(r2n):.2f}-{max(r2n):.2f}")
    print("  CUR/TWO rows are the same in the +bac block (they do not use bacteria other than the previous test for CUR).")
    # two-input coefficients, seed 0 / C-1
    r = [r for r in results if r["task"][1] == "C-1"][0]["two"]
    if "coef" in r:
        print(f"  two-input logistic, C-1 calibration (standardised inputs ln(1+s3), log_ground): intercept {r['coef'][0]:+.2f}, {r['coef'][1]:+.2f}, {r['coef'][2]:+.2f}")
    print()


def frequency(allres):
    for mname in ("MLR", "BLR", "MLR+bac", "BLR+bac"):
        cnt, gcnt, nrun = Counter(), Counter(), 0
        for key, results in allres.items():
            if key not in REQUIRED:
                continue
            for r in results:
                m = getm(r, mname)
                if m.get("skipped"):
                    continue
                nrun += 1
                for v in m["sel"]:
                    cnt[v] += 1
                for g in {group(v) for v in m["sel"]}:
                    gcnt[g] += 1
        print(f"\n[{mname}] across {nrun} fitted models (4 required scope-windows x (C-1, C-2, 3 JK x 20 seeds)):")
        print("   top variables (share of models selecting): " + "; ".join(f"{v} {c / nrun:.0%}" for v, c in cnt.most_common(18)))
        print("   by group (share of models with >=1 variable of the group): " + "; ".join(f"{g} {c / nrun:.0%}" for g, c in gcnt.most_common()))
        nv = [len(getm(r, mname)["sel"]) for k, rs in allres.items() if k in REQUIRED for r in rs]
        print(f"   variables per model: mean {np.mean(nv):.1f}, median {np.median(nv):.0f}, min {min(nv)}, max {max(nv)}")


def summary(allres):
    print("\n" + "=" * 150 + "\nPASS SUMMARY (strict / relaxed).  C-1 and C-2 = Y/n; JK = passes out of 20 seeds)")
    for key in REQUIRED + EXTRA:
        results = allres[key]
        print(f"\n  {key[0]}-{key[1]}:")
        for mname in MODELS[1:]:
            row = []
            for p in PARTS:
                rs = [r for r in results if r["task"][1] == p]
                ps = [passes(getm(r, mname), r["cur"]) for r in rs]
                if p.startswith("JK"):
                    row.append(f"{p} {sum(a for a, _ in ps)}/{sum(b for _, b in ps)} of {len(rs)}")
                else:
                    row.append(f"{p} {'Y' if ps[0][0] else 'n'}/{'Y' if ps[0][1] else 'n'}")
            print(f"    {mname:8s} " + " | ".join(row))
    print("\nMLR R2 (calibration), all runs in the 4 required scope-windows:")
    for mname in ("MLR", "MLR+bac"):
        r2 = [getm(r, mname)["r2"] for k, rs in allres.items() if k in REQUIRED for r in rs]
        r2 = [x for x in r2 if not np.isnan(x)]
        print(f"   {mname}: median {np.median(r2):.2f}, range {min(r2):.2f}-{max(r2):.2f}, n={len(r2)} (paper: median 0.26, range 0.15-0.51)")
        for key in REQUIRED + EXTRA:
            x = [getm(r, mname)["r2"] for r in allres[key]]
            print(f"      {key[0]}-{key[1]}: median {np.nanmedian(x):.2f}, range {np.nanmin(x):.2f}-{np.nanmax(x):.2f}")


def write_csv(allres):
    rows = []
    for key in REQUIRED:
        for r in allres[key]:
            scope, win = key
            _, pname, seed = r["task"]
            c = r["cur"]
            for mname in MODELS[1:]:
                m = getm(r, mname)
                st, rl = passes(m, c)
                rows.append(dict(scope=scope, period="2015 onward" if win == "i" else "2022 onward", split=pname, seed=seed, model=mname,
                                 n_build=r["ncal"], n_kept=r["nval"], fail_build=r["pcal"], fail_kept=r["pval"],
                                 cur_sens_build=c["cs"], cur_spec_build=c["cp"], cur_sens_kept=c["vs"], cur_spec_kept=c["vp"],
                                 eased_sens_build=m.get("ecs", np.nan), eased_spec_build=m.get("ecp", np.nan),
                                 eased_sens_kept=m.get("evs", np.nan), eased_spec_kept=m.get("evp", np.nan), eased_pass=passes_eased(m, c),
                                 orig_sens_build=m["cs"], orig_spec_build=m["cp"], orig_sens_kept=m["vs"], orig_spec_kept=m["vp"],
                                 orig_pass_strict=st, orig_pass_relaxed=rl, selected=";".join(m["sel"]), skipped=bool(m.get("skipped", False))))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(OUT, "check6_all_rows.csv"), index=False)
    g = []
    for (scope, period, model, split), d in df.groupby(["scope", "period", "model", "split"], sort=False):
        d0 = d[d.seed == 0] if split.startswith("JK") else d
        rec = dict(scope=scope, period=period, model=model, split=split, n_runs=len(d),
                   eased_passes=int(d.eased_pass.sum()), orig_strict_passes=int(d.orig_pass_strict.sum()), orig_relaxed_passes=int(d.orig_pass_relaxed.sum()))
        for k in ["cur_sens_build", "cur_spec_build", "cur_sens_kept", "cur_spec_kept", "eased_sens_build", "eased_spec_build", "eased_sens_kept", "eased_spec_kept",
                  "orig_sens_build", "orig_spec_build", "orig_sens_kept", "orig_spec_kept"]:
            rec[k + ("_seed0" if split.startswith("JK") else "")] = d0[k].iloc[0]
            if split.startswith("JK"):
                rec[k + "_mean20"] = d[k].mean()
        g.append(rec)
    gd = pd.DataFrame(g)
    gd.to_csv(os.path.join(OUT, "check6_summary.csv"), index=False)
    print("\n" + "=" * 150 + "\nEASED RULE: pass summary (C-1, C-2: Y/n; JK: passes of 20)")
    for (scope, period), d in gd.groupby(["scope", "period"], sort=False):
        print(f"\n  scope {scope}, {period}")
        for model in MODELS[1:]:
            dd = d[d.model == model]
            print(f"    {model:8s} " + " | ".join(
                f"{r.split} {('Y' if r.eased_passes else 'n') if r.split.startswith('C') else str(r.eased_passes) + '/20'}" for r in dd.itertuples()))
    print("\nUNCHANGED RULE recomputation (strict: tuned spec>0.85; pass sens>0.30, >=cur+0.10, spec>0.85), headline TWO / B / 2022 onward:")
    for r in gd[(gd.model == "TWO") & (gd.scope == "B") & (gd.period == "2022 onward")].itertuples():
        if r.split.startswith("JK"):
            print(f"   {r.split}: seed0 val sens/spec {r.orig_sens_kept_seed0:.3f}/{r.orig_spec_kept_seed0:.3f}; mean20 val sens/spec {r.orig_sens_kept_mean20:.3f}/{r.orig_spec_kept_mean20:.3f}; strict passes {r.orig_strict_passes}/20")
        else:
            print(f"   {r.split}: val sens/spec {r.orig_sens_kept:.3f}/{r.orig_spec_kept:.3f}; strict pass {bool(r.orig_strict_passes)}")
    return df, gd


if __name__ == "__main__":
    print(DEVIATIONS)
    FULL = load()
    f, cols = FULL
    print(f"Full record: {len(f)} tests, {f.date.min().date()} to {f.date.max().date()}, exceedance rate {f.exceed.mean():.3f}; "
          f"{len(cols)} candidate columns before missingness filter.")
    print("Column groups:")
    gs = defaultdict(list)
    for c in cols:
        gs[group(c)].append(c)
    for g, v in gs.items():
        print(f"   {g}: {', '.join(v)}")
    print(f"Check: value==exceed*? mismatches between exceed and value>104: {int((f.exceed != (f.value > LIM)).sum())}; "
          f"min value {f.value.min()}, values at 10 (probable detection floor): {(f.value == 10).sum()}; max {f.value.max()}")
    allkeys = REQUIRED + EXTRA
    for k in allkeys:
        DATA[k] = build(*k)
    tasks = []
    for k in allkeys:
        tasks += [(k, "C-1", 0), (k, "C-2", 0)]
        for p in ("JK-75/25", "JK-70/30", "JK-60/40"):
            tasks += [(k, p, s) for s in range(NSEEDS)]
    ctx = get_context("fork")
    with ctx.Pool(2) as pool:
        res = pool.map(run_task, tasks, chunksize=1)
    allres = defaultdict(list)
    for r in res:
        allres[r["task"][0]].append(r)
    for k in allkeys:
        report(k, allres[k])
    summary(allres)
    write_csv(allres)
    print("\n" + "=" * 150 + "\nVARIABLE SELECTION FREQUENCY")
    frequency(allres)
