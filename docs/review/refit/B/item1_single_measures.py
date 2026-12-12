"""Item 1 (+ parts of 4 and 5): the 38 single-measure tests against the two-input model, groups A, B, C of inputs-tried.md.
Usage: python3 -I item1_single_measures.py old|new
old = existing inputs (pooled_reruns_tests.csv: rain3, ground as fitted earlier); new = current record (refit/pooled_tests.csv).
Rain-built inputs: A14-A..., see 'rain_record' column in the output. Weights: 2,000 re-draws within group, seed 20261211, 5th and 95th percentiles
(weather measures: seed 20261212 re-seeded per measure, as in the earlier run)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from features import build
which = sys.argv[1]; t = build(load(which)); y = t.failed.to_numpy(float); yr = t.year.to_numpy(); g = t.group.to_numpy()
B = base_X(t); N = len(t); allm = np.ones(N, bool); usable = t.tide_state.notna().to_numpy()
doy = t.date.dt.dayofyear.to_numpy(); sn, cs = np.sin(2 * np.pi * doy / 365.25), np.cos(2 * np.pi * doy / 365.25); wet = t.date.dt.month.isin([11, 12, 1, 2, 3, 4]).to_numpy(float)
rows = []
def add(id_, grp, name, r, rain_record, terms=None, note=""):
    row = {"id": id_, "kind": grp, "input": name, "rain_record_in_input": rain_record, "tests": r["n"], "n_county": r["n_county"], "n_surfrider": r["n_surfrider"],
           "base": r.get("base_all"), "with": r.get("with_all"), "change": r.get("d_all"), "d_county": r.get("d_county"), "d_surfrider": r.get("d_surfrider"),
           "weight_text": fmt_w(r["weights"]), "terms": terms or "", "bad_draws": r["bad_draws"], "note": note}
    for k, (a, b, c) in enumerate(r["weights"][:3]): row[f"w{k+1}"], row[f"w{k+1}_lo"], row[f"w{k+1}_hi"] = a, b, c
    rows.append(row); print(id_, name[:50], r["n"], round(r.get("base_all", np.nan), 4), round(r.get("with_all", np.nan), 4), round(r.get("d_all", np.nan), 4), row["weight_text"], flush=True)
def ext(id_, grp, name, extra, mask=None, rain_record="none (input does not use rain)", terms=None, note="", seed_override=None):
    m = allm if mask is None else np.asarray(mask, bool)
    r = test_candidate(t, extra, m, name=name); add(id_, grp, name, r, rain_record, terms, note)
def alt(id_, grp, name, Xalt, newcols, mask=None, rain_record="", terms=None, note=""):
    m = allm if mask is None else np.asarray(mask, bool); Z = np.column_stack(Xalt)
    pb = cv_pred(B, y, yr, m); pw = cv_pred(Z, y, yr, m); r = {"n": int(m.sum()), "n_county": int((m & (g == "county")).sum()), "n_surfrider": int((m & (g == "surfrider")).sum())}
    for lab, k in (("all", m), ("county", m & (g == "county")), ("surfrider", m & (g == "surfrider"))):
        r["base_" + lab] = auc(pb[k], y[k].astype(bool)); r["with_" + lab] = auc(pw[k], y[k].astype(bool)); r["d_" + lab] = r["with_" + lab] - r["base_" + lab]
    f, lo, hi, bad = boot_w(Z, y, g, m, newcols); r["weights"] = list(zip(f, lo, hi)); r["bad_draws"] = bad; add(id_, grp, name, r, rain_record, terms, note)
fin = lambda a: np.isfinite(np.asarray(a, float))
# ---- A. added to the model
ext("A01", "A", "Highest predicted high water in the 24 hours before (T1)", [t.T1.to_numpy()])
ext("A02", "A", "Sea level above the predicted tide (T2)", [t.T2.to_numpy()], t.T2.notna().to_numpy())
ext("A03", "A", "Highest observed water in the 48 hours before (T3)", [t.T3.to_numpy()], t.T3.notna().to_numpy())
ext("A04", "A", "Weekend", [t.weekend.to_numpy()])
ext("A05", "A", "Most recent creek-mouth ocean result public that morning (log10)", [t.logrec.to_numpy()], fin(t.logrec))
ext("A06", "A", "Average of the county's results posted 4 to 10 weeks earlier (lag_roll)", [t.lag_roll.to_numpy()], t.lag_roll.notna().to_numpy(), note="from saved frame (bacteria results; no rain)")
ext("A07", "A", "Rain at a gauge on the previous day (log10)", [t.Lgr1.to_numpy()], t.gr_prev1.notna().to_numpy(), rain_record="gauge series as saved in rule_frames.pkl (raw gauge file not in the repository; cannot be rebuilt)")
ext("A08", "A", "Falling tide at 09:00 (lower at 10:00 than at 08:00)", [t.ebb9.to_numpy()])
ext("A09", "A", "Offshore wave height, average over 24 hours", [t.avg24.to_numpy()], t.avg24.notna().to_numpy())
ext("A10", "A", "Offshore wave height, highest in 72 hours", [t.max72.to_numpy()], t.max72.notna().to_numpy())
ext("A11", "A", "Offshore swell from the west and north-west only, 24 hours", [t.west250.to_numpy()], t.west250.notna().to_numpy())
ext("A12", "A", "Dry-weather flow of neighbouring creeks (groundwater stand-in), added", [t.bf.to_numpy()], t.bf.notna().to_numpy(), note="USGS flow; no rain")
ext("A13", "A", "That flow, above or below normal for the date, added", [t.anom.to_numpy()], t.anom.notna().to_numpy(), note="USGS flow; no rain")
ext("A14", "A", "Time of year (smooth season, two terms), added to rain and ground wetness", [sn, cs], terms="sin, cos of day of year")
ext("A15", "A", "The Coalition's creek-mouth result from 5 to 9 days earlier (log10), reading A", [np.log10(t.crkA.where(t.crkA > 0)).to_numpy()], t.crkA.notna().to_numpy(), note="Coalition counts; no rain")
ext("A15b", "A", "Same, second reading of 'most recent' (5 to 9 days, latest in window), reading B", [np.log10(t.crkB.where(t.crkB > 0)).to_numpy()], t.crkB.notna().to_numpy(), note="not one of the 38; reported in the note of inputs-tried")
# 14 weather measures: standardised on the tests used; seed 20261212 per measure
for k, col in enumerate([c for c in t.columns if c.startswith("wx|")]):
    m = t[col].notna().to_numpy(); x = t[col].to_numpy(); zz = (x - np.nanmean(x[m])) / np.nanstd(x[m]); Z = np.column_stack([B, np.nan_to_num(zz)])
    pb = cv_pred(B, y, yr, m); pw = cv_pred(Z, y, yr, m); r = {"n": int(m.sum()), "n_county": int((m & (g == "county")).sum()), "n_surfrider": int((m & (g == "surfrider")).sum())}
    for lab, kk in (("all", m), ("county", m & (g == "county")), ("surfrider", m & (g == "surfrider"))):
        r["base_" + lab] = auc(pb[kk], y[kk].astype(bool)); r["with_" + lab] = auc(pw[kk], y[kk].astype(bool)); r["d_" + lab] = r["with_" + lab] - r["base_" + lab]
    f, lo, hi, bad = boot_w(Z, y, g, m, [3], seed=20261212); r["weights"] = list(zip(f, lo, hi)); r["bad_draws"] = bad
    add(f"A16.{k+1:02d}", "A", col[3:] + " (per standard deviation)", r, "none (temperature/sunshine; no rain)", note="one of 14 measures; weight per standard deviation")
# ---- B. in place of one of the model's inputs
alt("B01", "B", "Time of year in place of ground wetness", [np.ones(N), B[:, 1], sn, cs], [2, 3], rain_record="rain3 only (rain term unchanged)")
alt("B02", "B", "November to April, yes or no, in place of ground wetness", [np.ones(N), B[:, 1], wet], [2], rain_record="rain3 only")
alt("B03", "B", "Dry-weather flow of neighbouring creeks in place of the ground index", [np.ones(N), B[:, 1], np.nan_to_num(t.bf.to_numpy())], [2], t.bf.notna().to_numpy(), rain_record="rain3 only; flow is USGS")
alt("B04", "B", "Rain on each of the three days separately, in place of the three-day total", [np.ones(N), np.log1p(t.p0), np.log1p(t.p1), np.log1p(t.p2), B[:, 2]], [1, 2, 3], rain_record="p0,p1,p2 = weather_daily (current) in BOTH old and new runs, as in the earlier run; ground differs", note="old run reproduces the earlier cell, which paired current daily rain with the earlier ground index")
# ---- C. describes the moment of sampling (438 tests with usable time)
h = t.tide_height_m.to_numpy(); fl = t.falling.to_numpy(); hr = t.hour.to_numpy()
ext("C01", "C", "Tide height at sampling", [h], usable)
ext("C02", "C", "Tide height and direction at sampling", [h, fl], usable, terms="height; falling")
st = [(t.tide_state == s).to_numpy(float) for s in ("Low", "Mid-incoming", "Mid-outgoing")]
ext("C03", "C", "Tide in four states at sampling (against High)", st, usable, terms="Low; Mid-incoming; Mid-outgoing")
ext("C04", "C", "Hour of sampling", [hr], usable)
ext("C05", "C", "Hour of sampling and weekend together", [hr, t.weekend.to_numpy()], usable, terms="hour; weekend")
df = pd.DataFrame(rows); df.to_csv(OUT + f"item1_results_{which}.csv", index=False); print("written", len(df))
