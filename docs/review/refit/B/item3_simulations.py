"""Item 3: simulations behind the 0.01 margin (C.1). Usage: python3 -I item3_simulations.py old|new
Same order of random draws as the earlier cell (seed 20261211): 600 shuffles x 3 kinds, 2000 paired re-draws, 300 simulated outcomes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
which = sys.argv[1]; T = load(which); T = T[T.tide_state.notna()].reset_index(drop=True)
y0 = T.failed.to_numpy(float); yr = T.year.to_numpy(); B = base_X(T); h = T.tide_height_m.to_numpy(); f_ = T.falling.to_numpy(); t1 = T.T1.to_numpy()
n = len(y0); print(which, "tests", n, "failed", int(y0.sum()), flush=True)
def cvp(X, y): return cv_pred(X, y, yr)
A = lambda p, y, i=None: auc(p if i is None else p[i], (y if i is None else y[i]).astype(bool))
pb = cvp(B, y0); base = A(pb, y0); rng = np.random.default_rng(SEED); out = []
for nm, k in [("one shuffled input (tide height)", 1), ("two shuffled inputs (height, falling)", 2), ("three noise inputs", 3)]:
    g = []
    for _ in range(600):
        i = rng.permutation(n); cols = [h[i]] if k == 1 else [h[i], f_[i]] if k == 2 else list(rng.normal(size=(3, n)))
        g.append(A(cvp(np.column_stack([B] + cols), y0), y0) - base)
    g = np.array(g)
    out.append(dict(part="shuffle", what=nm, mean=g.mean(), sd=g.std(), p5=np.percentile(g, 5), p95=np.percentile(g, 95), share_ge_001=np.mean(g >= .01), share_ge_0015=np.mean(g >= .015), share_ge_002=np.mean(g >= .02), share_negative=np.mean(g < 0), n_tries=600))
    print(out[-1], flush=True)
c = {"height": cvp(np.column_stack([B, h]), y0), "height+falling (B)": cvp(np.column_stack([B, h, f_]), y0), "T1": cvp(np.column_stack([B, t1]), y0), "height+T1": cvp(np.column_stack([B, h, t1]), y0), "height+falling+T1": cvp(np.column_stack([B, h, f_, t1]), y0)}
idx = [rng.integers(0, n, n) for _ in range(2000)]
for nm, p in c.items():
    d = np.array([A(p, y0, i) - A(pb, y0, i) for i in idx])
    out.append(dict(part="paired redraws", what=nm, gain=A(p, y0) - base, p5=np.percentile(d, 5), p95=np.percentile(d, 95), n_tries=2000)); print(out[-1], flush=True)
out.append(dict(part="base", what="base score on these tests", gain=base, p5=np.percentile([A(pb, y0, i) for i in idx], 5), p95=np.percentile([A(pb, y0, i) for i in idx], 95), corr_height_T1=float(np.corrcoef(h, t1)[0, 1])))
Xh = np.column_stack([B, h]); w = fit_logistic(Xh, y0); pt = predict(Xh, w); g = []
for _ in range(300):
    ys = (rng.random(n) < pt).astype(float); g.append(A(cvp(Xh, ys), ys) - A(cvp(B, ys), ys))
g = np.array(g)
out.append(dict(part="power simulation", what="if the fitted height effect were exactly true", median=np.median(g), mean=g.mean(), p5=np.percentile(g, 5), p95=np.percentile(g, 95), share_ge_001=np.mean(g >= .01), share_ge_002=np.mean(g >= .02), fitted_height_weight=w[3], n_tries=300))
print(out[-1])
pd.DataFrame(out).to_csv(OUT + f"item3_simulations_{which}.csv", index=False)
