"""Builds results_all_inputs.csv from the item outputs, plus flags. Run after items 1-7."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
B = os.path.dirname(os.path.abspath(__file__)) + "/"
pub = pd.read_csv("/mnt/user-data/uploads/pacifica-beach-water/docs/review/inputs_tried.csv")
pub["key"] = pub.input.str[:40]
o = pd.read_csv(B + "item1_results_old.csv").set_index("id"); n = pd.read_csv(B + "item1_results_new.csv").set_index("id")
MAP = {"A01": "Highest predicted high water", "A02": "Sea level above", "A03": "Highest observed water", "A04": "Weekend", "A05": "Most recent creek-mouth", "A06": "Average of the county", "A07": "Rain at a gauge", "A08": "Falling tide",
       "A09": "Offshore wave height, average", "A10": "Offshore wave height, highest", "A11": "Offshore swell", "A12": "Dry-weather flow of neighbouring creeks (groundwater", "A13": "That flow", "A14": "Time of year (smooth season), added",
       "A15": "The Coalition's creek-mouth result from 5", "B01": "Time of year in place of", "B02": "November to April", "B03": "Dry-weather flow of neighbouring creeks in place", "B04": "Rain on each of the three days",
       "C01": "Tide height at sampling", "C02": "Tide height and direction", "C03": "Tide in four states", "C04": "Hour of sampling", "C05": "Hour of sampling and weekend"}
def pubrow(i):
    k = "Air temperature (mean and maximum)" if i.startswith("A16") else MAP.get(i)
    if k is None: return None
    r = pub[pub.input.str.startswith(k)]
    return r.iloc[0] if len(r) else None
def outcome(r, tag):
    ch, dc, ds = r["change"], r["d_county"], r["d_surfrider"]; kind = r["kind"]
    ws = [(r[f"w{k}_lo"], r[f"w{k}_hi"]) for k in (1, 2, 3) if not pd.isna(r.get(f"w{k}_lo"))]
    excl = any((lo > 0) or (hi < 0) for lo, hi in ws)
    if kind == "B": return "not adopted (in place of an input)" + ("; lower" if ch < 0 else "")
    if ch >= 0.01 - 1e-12 and dc >= -0.01 - 1e-12 and ds >= -0.01 - 1e-12: return "ADOPTED"
    if excl and ch >= 0: return "finding"
    if excl and ch < 0: return "range excludes zero but lowers the score (null)"
    return "null"
rows = []
for i in o.index:
    a, b = o.loc[i], n.loc[i]; p = pubrow(i)
    r = {"id": i, "kind": a.kind, "input": a.input, "rain_record_in_input": a.rain_record_in_input,
         "published_tests": None if p is None else p.tests, "published_without": None if p is None else p.score_without, "published_with": None if p is None else p.score_with, "published_change": None if p is None else p.change, "published_weight": None if p is None else p.weight_90pct_range,
         "old_tests": a.tests, "old_without": a.base, "old_with": a["with"], "old_change": a.change, "old_d_county": a.d_county, "old_d_surfrider": a.d_surfrider, "old_weight_90": a.weight_text, "old_outcome": outcome(a, "old"),
         "new_tests": b.tests, "new_without": b.base, "new_with": b["with"], "new_change": b.change, "new_d_county": b.d_county, "new_d_surfrider": b.d_surfrider, "new_weight_90": b.weight_text, "new_outcome": outcome(b, "new"),
         "shift_in_change": b.change - a.change, "reproduced_published_change_to_0.001": (None if p is None or str(p.change) in ("nan",) or "to" in str(p.change) else abs(float(str(p.change).replace("+", "")) - round(a.change, 3)) <= 0.0011)}
    r["crosses_adoption_margin_new"] = bool(b.change >= 0.01 - 1e-12); r["outcome_changed"] = r["old_outcome"] != r["new_outcome"]
    r["weight_range_side_of_zero_changed"] = any(((o.loc[i, f"w{k}_lo"] > 0) or (o.loc[i, f"w{k}_hi"] < 0)) != ((n.loc[i, f"w{k}_lo"] > 0) or (n.loc[i, f"w{k}_hi"] < 0)) for k in (1, 2, 3) if not pd.isna(o.loc[i, f"w{k}_lo"]))
    rows.append(r)
# D tests
d = pd.read_csv(B + "item5_creek_same_morning.csv"); ds = d[d.rain_record == "saved"].reset_index(drop=True); dr = d[d.rain_record == "rebuilt"].reset_index(drop=True); de = d[d.rain_record == "earlier"].reset_index(drop=True)
pd_ = pub[pub.kind.str.startswith("D")].reset_index(drop=True)
for k in range(7):
    a, b, e = ds.loc[k], dr.loc[k], de.loc[k]; p = pd_.iloc[k] if k < 5 else None
    wt = lambda x: "; ".join(f"{x[f'w{j}']:+.2f} ({x[f'w{j}_lo']:+.2f} to {x[f'w{j}_hi']:+.2f})" for j in (1, 2) if not pd.isna(x.get(f"w{j}")))
    rows.append({"id": a.variant.split()[0], "kind": "D", "input": a.variant[3:], "rain_record_in_input": "county rain3 and ground: the pairs table was already built from the current record (identical to refit table on all dates); 'earlier-download' variant given in item5_creek_same_morning.csv", "published_tests": None if p is None else p.tests,
                 "published_without": None if p is None else p.score_without, "published_with": None if p is None else p.score_with, "published_change": None if p is None else p.change, "published_weight": None if p is None else p.weight_90pct_range,
                 "old_tests": a.n, "old_without": a.base, "old_with": a["with"], "old_change": a.change, "old_weight_90": wt(a), "new_tests": b.n, "new_without": b.base, "new_with": b["with"], "new_change": b.change, "new_weight_90": wt(b), "shift_in_change": b.change - a.change,
                 "old_outcome": "null", "new_outcome": "null", "note": f"if built on the earlier download: change {e.change:+.3f}, weight {wt(e)}"})
# E: automatic selection
so = pd.read_csv(B + "item2_selection_scores_old.csv"); sn = pd.read_csv(B + "item2_selection_scores_new.csv")
for sch in ("hidden year", "forward"):
    for m in ("stepwise", "logistic"):
        a = so[(so.model == m) & (so.scheme == sch)].iloc[0]; b = sn[(sn.model == m) & (sn.scheme == sch)].iloc[0]; a0 = so[(so.model == "two-input") & (so.scheme == sch)].iloc[0]; b0 = sn[(sn.model == "two-input") & (sn.scheme == sch)].iloc[0]
        rows.append({"id": f"E.{m}.{sch}", "kind": "E", "input": f"Automatic selection ({m}), score {sch}", "rain_record_in_input": "rain candidates rebuilt from weather_daily/rain_context; gauge-rain candidates (gr_*) kept as saved", "published_tests": 448,
                     "old_tests": 448, "old_without": a0["all"], "old_with": a["all"], "old_change": a["all"] - a0["all"], "new_tests": 448, "new_without": b0["all"], "new_with": b["all"], "new_change": b["all"] - b0["all"], "shift_in_change": (b["all"] - b0["all"]) - (a["all"] - a0["all"]), "old_outcome": "not adopted", "new_outcome": "not adopted"})
# G: other shapes
g_o = pd.read_csv(B + "item6b_two_models_old.csv"); g_n = pd.read_csv(B + "item6b_two_models_new.csv")
for k in range(1, 6):
    a, b = g_o.iloc[k], g_n.iloc[k]
    rows.append({"id": f"G{k}", "kind": "G", "input": a.structure, "rain_record_in_input": "rain3 and ground of the table", "published_tests": 448, "old_tests": 448, "old_without": g_o.iloc[0]["all"], "old_with": a["all"], "old_change": a.d_all, "old_d_county": a.d_county, "old_d_surfrider": a.d_surfrider,
                 "new_tests": 448, "new_without": g_n.iloc[0]["all"], "new_with": b["all"], "new_change": b.d_all, "new_d_county": b.d_county, "new_d_surfrider": b.d_surfrider, "shift_in_change": b.d_all - a.d_all, "old_outcome": "not adopted", "new_outcome": "not adopted"})
# F hourly rain
h_o = pd.read_csv(B + "item5b_hourly_rain_old.csv"); h_n = pd.read_csv(B + "item5b_hourly_rain_new.csv")
rows.append({"id": "F3", "kind": "F", "input": "Rain counted hour by hour in place of reconstructed rain (county tests only)", "rain_record_in_input": "rain_hourly (current) vs rain3 (old: earlier download; new: current)", "published_tests": 243, "published_without": 0.726, "published_with": 0.722,
             "old_tests": 243, "old_without": h_o.auc_fail[0], "old_with": h_o.auc_fail[1], "old_change": h_o.auc_fail[1] - h_o.auc_fail[0], "new_tests": 243, "new_without": h_n.auc_fail[0], "new_with": h_n.auc_fail[1], "new_change": h_n.auc_fail[1] - h_n.auc_fail[0], "shift_in_change": (h_n.auc_fail[1] - h_n.auc_fail[0]) - (h_o.auc_fail[1] - h_o.auc_fail[0]), "old_outcome": "not adopted", "new_outcome": "not adopted"})
for i, nm, pw, pwo, nt in [("F1", "Volunteer rain gauge in place of reconstructed rain (county tests)", 0.710, 0.726, 243), ("F2", "Automated rain gauge (Pilarcitos Dam) in place of reconstructed rain (county tests, 210)", 0.709, 0.709, 210)]:
    rows.append({"id": i, "kind": "F", "input": nm, "published_tests": nt, "published_without": pwo, "published_with": pw, "rain_record_in_input": "gauge record not in repository: CANNOT BE REGENERATED", "note": "only the baseline can be recomputed: " + (f"county 243 tests {h_n.auc_fail[0]:.3f}" if i == "F1" else "county tests from 15 Aug 2022 (210): old 0.709, new 0.710")})

# F2: looks at part of the record
fa = {w: pd.read_csv(B + f"item6a_dry_days_{w}.csv") for w in ("old", "new")}; fc = {w: pd.read_csv(B + f"item6c_past_weather_{w}.csv") for w in ("old", "new")}; fd = {w: pd.read_csv(B + f"item6d_weather_in_place_of_ground_{w}.csv") for w in ("old", "new")}
def dd_summary(w):
    a = fa[w]; A = a[a.tests == "A"]; Bb = a[a.tests == "B"]; l = Bb[Bb.measure == "rain past 14 days (log)"].iloc[0]
    return f"{int(A.n.iloc[0])} dry-day tests: ground-only {A.score_ground_only.iloc[0]:.3f}, best change {A.change.max():+.3f}, none >= +0.01; {int(Bb.n.iloc[0])} tests dry a week: rain over 14 days {l.change:+.3f}, weight {l.weight_per_sd:.2f} ({l.lo:.2f} to {l.hi:.2f})"
rows.append({"id": "F2a", "kind": "F2", "input": "About twenty measures added to the ground index on dry days (exploration)", "rain_record_in_input": "dry-day set from table rain3; measures from rain_context (current in both runs)", "published_tests": "331 / 236", "published_weight": "None raised the score by 0.01 on 331; 14-day rain +0.015 on 236",
             "old_tests": "331 / 236", "old_weight_90": dd_summary("old"), "new_tests": "330 / 236", "new_weight_90": dd_summary("new"), "old_outcome": "lead (14-day rain)", "new_outcome": "lead (14-day rain)"})
def pw_summary(w):
    c = fc[w]; return "; ".join(f"{s}: {g.change.min():+.4f} to {g.change.max():+.4f}" for s, g in c.groupby("tests"))
rows.append({"id": "F2b", "kind": "F2", "input": "The 14 past-weather measures on all tests, the dry season and dry days", "rain_record_in_input": "temperature/sunshine (no rain); base model from table", "published_weight": "All lowered the score (dry season and dry days)",
             "old_weight_90": pw_summary("old"), "new_weight_90": pw_summary("new"), "old_outcome": "null, all lowered", "new_outcome": "null; one dry-season measure (mean temperature, 30 days) +0.0006, i.e. not lowered"})
rows.append({"id": "F2c", "kind": "F2", "input": "Past temperature and sunshine in place of the ground index", "rain_record_in_input": "rain3 only", "published_weight": "Best 0.688 (max temperature 60 days) against 0.708",
             "old_without": 0.7078, "old_with": fd["old"].score.max(), "new_without": 0.7090, "new_with": fd["new"].score.max(), "old_outcome": "not adopted", "new_outcome": "not adopted"})
df = pd.DataFrame(rows); df.to_csv(B + "results_all_inputs.csv", index=False)
print(df[["id", "kind", "old_change", "new_change", "shift_in_change", "old_outcome", "new_outcome", "outcome_changed", "weight_range_side_of_zero_changed", "crosses_adoption_margin_new"]].round(4).to_string())
