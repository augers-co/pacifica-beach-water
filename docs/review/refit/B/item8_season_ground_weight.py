"""Ground-index weight when the smooth season is added (C.2, Section 3.5): weight, 90% range, and score of rain+ground+season. Overlaps Part A (time-of-year results). Usage: python3 -I item8_season_ground_weight.py old|new"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
which = sys.argv[1]; t = load(which); y = t.failed.to_numpy(float); g = t.group.to_numpy(); doy = t.date.dt.dayofyear.to_numpy()
Z = np.column_stack([base_X(t), np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25)]); f, lo, hi, bad = boot_w(Z, y, g, np.ones(len(t), bool), [2])
sc = auc(cv_pred(Z, y, t.year.to_numpy()), y.astype(bool)); print(which, "ground weight with season", round(f[0], 3), round(lo[0], 3), round(hi[0], 3), "score", round(sc, 4), "ground weight alone", round(fit_logistic(base_X(t), y)[2], 3))
pd.DataFrame([{"ground_weight_with_season": f[0], "lo": lo[0], "hi": hi[0], "score_rain_ground_season": sc}]).to_csv(OUT + f"item8_season_ground_weight_{which}.csv", index=False)
