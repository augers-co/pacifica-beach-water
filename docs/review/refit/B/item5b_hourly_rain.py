"""Rain counted hour by hour (v0.2-rain-source.md candidate C) against the daily model rain (A), on the county's 243 tests, as in the earlier plan.
Usage: python3 -I item5b_hourly_rain.py old|new.  old = county rows of the table as fitted earlier (rain3, ground); new = county rows of the current-record table.
Hourly rain: rain_hourly (stored on a fixed UTC-7 clock, hour-ending stamps) moved to Pacific time with daylight saving, summed over the 72 hours ending 07:00 on the test day.
Not rerunnable here: B (volunteer CoCoRaHS gauge) and the automated gauge (Pilarcitos Dam, CDEC): those records are not in the database or the repository."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
which = sys.argv[1]; T = load(which); T = T[T.group == "county"].reset_index(drop=True)
c = con(); rh = pd.read_sql("select dt, precip_mm from rain_hourly", c); c.close()
rh["dt"] = pd.to_datetime(rh.dt); rh["utc"] = rh.dt + pd.Timedelta(hours=7)
rh["pac"] = rh.utc.dt.tz_localize("UTC").dt.tz_convert("America/Los_Angeles").dt.tz_localize(None)
s = rh.set_index("pac").precip_mm.astype(float).fillna(0)
s = s[~s.index.duplicated(keep="first")]
R72 = []
for d in T.date:
    end = d + pd.Timedelta(hours=7); R72.append(s[(s.index > end - pd.Timedelta(hours=72)) & (s.index <= end)].sum())
T["r72h"] = R72
y = T.failed.to_numpy(float); yr = T.year.to_numpy(); y3 = T.far_over.to_numpy(bool); g = T.group.to_numpy()
def run(rain, label, X0=None):
    X = np.column_stack([np.ones(len(T)), np.log1p(rain), np.log10(np.maximum(T.ground.to_numpy(), 1))]); p = cv_pred(X, y, yr); pf = fwd_pred(X, y, yr); ok = ~np.isnan(pf)
    f, lo, hi, bad = boot_w(X, y, g, np.ones(len(T), bool), [0, 1, 2], groups=("county",))
    return {"rain": label, "which": which, "tests": len(T), "auc_fail": auc(p, y.astype(bool)), "auc_far": auc(p, y3), "brier": float(np.mean((p - y) ** 2)), "fwd_fail": auc(pf[ok], y[ok].astype(bool)), "fwd_far": auc(pf[ok], y3[ok]),
            "b0": f[0], "b1": f[1], "b2": f[2], "b1_lo": lo[1], "b1_hi": hi[1], "b2_lo": lo[2], "b2_hi": hi[2], "max_rain_mm": float(np.max(rain)), "max_rain_date": str(T.date[int(np.argmax(rain))].date())}
res = [run(T.rain3.to_numpy(), "A daily model rain (rain3)"), run(T.r72h.to_numpy(), "C hourly model rain, 72 h to 07:00")]
r = pd.DataFrame(res); print(r.round(4).T.to_string()); r.to_csv(OUT + f"item5b_hourly_rain_{which}.csv", index=False)
print("max |r72h - rain3|", float((T.r72h - T.rain3).abs().max()))
