"""Shared helpers for Part B scripts. Same fitting/scoring as pipeline/forecast_rule.py (copied, unpenalised Newton logistic, rank-based AUC)."""
import sys, os, glob, sqlite3
sys.dont_write_bytecode = True
import numpy as np, pandas as pd
UP = "/mnt/user-data/uploads/pacifica-beach-water/"
DBPATH = UP + "data/pacifica.db"
QD = UP + "data/session-backup-2026-11-19/forecast_lab/"
OLD_TBL = "/mnt/user-data/outputs/review/pooled_reruns_tests.csv"
NEW_TBL = "/mnt/user-data/outputs/docs/review/refit/pooled_tests.csv"
OUT = os.path.dirname(os.path.abspath(__file__)) + "/"
SEED = 20261211

def con():
    return sqlite3.connect("file:" + DBPATH + "?mode=ro", uri=True)

def fit_logistic(X, y, iters=100):
    b = np.zeros(X.shape[1])
    for _ in range(iters):
        p = 1.0 / (1.0 + np.exp(-(X @ b)))
        step = np.linalg.solve(X.T @ (X * (p * (1 - p))[:, None]), X.T @ (y - p))
        b = b + step
        if np.max(np.abs(step)) < 1e-12: break
    return b

def predict(X, b): return 1.0 / (1.0 + np.exp(-(X @ b)))

def auc(score, y):
    score, y = np.asarray(score, float), np.asarray(y, bool)
    n1, n0 = y.sum(), (~y).sum()
    if n1 == 0 or n0 == 0: return float("nan")
    r = pd.Series(score).rank().to_numpy()
    return float((r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))

def load(which):
    t = pd.read_csv({"old": OLD_TBL, "new": NEW_TBL}[which], parse_dates=["date"])
    t["year"] = t.date.dt.year
    return t

def base_X(t):
    return np.column_stack([np.ones(len(t)), np.log1p(t.rain3.to_numpy()), np.log10(np.maximum(t.ground.to_numpy(), 1))])

def cv_pred(X, y, yr, mask=None):
    """Each year hidden in turn, fitted on the other years (within mask). NaN outside mask."""
    m = np.ones(len(y), bool) if mask is None else mask
    p = np.full(len(y), np.nan)
    for t in np.unique(yr[m]):
        tr = m & (yr != t); te = m & (yr == t)
        p[te] = predict(X[te], fit_logistic(X[tr], y[tr]))
    return p

def fwd_pred(X, y, yr, mask=None, years=(2024, 2025, 2026)):
    m = np.ones(len(y), bool) if mask is None else mask
    p = np.full(len(y), np.nan)
    for t in years:
        tr = m & (yr < t); te = m & (yr == t)
        if te.sum() == 0 or tr.sum() == 0: continue
        p[te] = predict(X[te], fit_logistic(X[tr], y[tr]))
    return p

def boot_w(X, y, g, mask, cols, reps=2000, seed=SEED, groups=("county", "surfrider")):
    """Weights refitted on re-draws within group; returns (point, lo5, hi95, n_failed_draws)."""
    rng = np.random.default_rng(seed)
    idx = [np.flatnonzero(mask & (g == s)) for s in groups]; idx = [a for a in idx if len(a)]
    W = []; bad = 0
    for _ in range(reps):
        i = np.concatenate([rng.choice(a, len(a)) for a in idx])
        try: W.append(fit_logistic(X[i], y[i])[cols])
        except Exception: bad += 1
    W = np.array(W); f = fit_logistic(X[mask], y[mask])[cols]
    lo, hi = np.percentile(W, [5, 95], axis=0)
    return np.atleast_1d(f), np.atleast_1d(lo), np.atleast_1d(hi), bad

def test_candidate(t, extra, mask=None, fit_extra_for_missing=True, name="", bootreps=2000):
    """Base model vs base + extra columns on the same tests (mask). Returns dict with AUC all/county/surfrider, change, weights with 90% ranges."""
    y = t.failed.to_numpy(float); yr = t.year.to_numpy(); g = t.group.to_numpy()
    m = np.ones(len(t), bool) if mask is None else np.asarray(mask, bool)
    E = np.column_stack([np.asarray(e, float) for e in extra]) if not isinstance(extra, np.ndarray) else extra
    E = np.nan_to_num(E, nan=0.0)
    B = base_X(t); Z = np.column_stack([B, E])
    pb = cv_pred(B, y, yr, m); pw = cv_pred(Z, y, yr, m)
    r = {"name": name, "n": int(m.sum()), "n_county": int((m & (g == "county")).sum()), "n_surfrider": int((m & (g == "surfrider")).sum())}
    for lab, k in (("all", m), ("county", m & (g == "county")), ("surfrider", m & (g == "surfrider"))):
        if k.sum() > 0 and y[k].sum() > 0 and (1 - y[k]).sum() > 0:
            r["base_" + lab] = auc(pb[k], y[k].astype(bool)); r["with_" + lab] = auc(pw[k], y[k].astype(bool)); r["d_" + lab] = r["with_" + lab] - r["base_" + lab]
    cols = list(range(3, Z.shape[1]))
    f, lo, hi, bad = boot_w(Z, y, g, m, cols, reps=bootreps)
    r["weights"] = [(float(a), float(b), float(c)) for a, b, c in zip(f, lo, hi)]; r["bad_draws"] = bad
    r["pb"] = pb; r["pw"] = pw
    return r

def fmt_w(ws, nd=2):
    return "; ".join(f"{a:+.{nd}f} ({b:+.{nd}f} to {c:+.{nd}f})" for a, b, c in ws)
