#!/usr/bin/env python3
"""Builds side_by_side.csv and replacements.csv from res_old/ and res_new/ (written by analysis.py).

    python3 -I build_outputs.py --paper PAPER.md --dir A_DIR
Every `old` string is checked to occur exactly once in the paper; rows where old == new are dropped.
"""
import argparse, os
from decimal import Decimal, ROUND_HALF_UP
import numpy as np, pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--paper", required=True); ap.add_argument("--dir", required=True)
a = ap.parse_args()
D = a.dir
paper = open(a.paper, encoding="utf-8").read()


def rd(x, nd):
    return Decimal(repr(round(float(x), 10))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP)


def pc(x):
    return f"{rd(100 * x, 0)}%"


def f(x, nd):
    s = str(rd(x, nd))
    return s


def ld(kind):
    return {f_[:-4]: pd.read_csv(os.path.join(D, kind, f_), keep_default_na=False) for f_ in os.listdir(os.path.join(D, kind)) if f_.endswith(".csv")}


O, N = ld("res_old"), ld("res_new")
so = O["scalars"].set_index("name").value; sn = N["scalars"].set_index("name").value
rows = []


def R(where, old, new, source):
    rows.append(dict(where=where, old=old, new=new, source=source))


# ---- 2.3 equation, weights
wo, wn = O["a2_weights"], N["a2_weights"]
S23 = "2.3 The model"
R(S23, f"z = {f(wo.weight[0],3)} + {f(wo.weight[1],3)} \\ln(1 + R_3) - {f(-wo.weight[2],3)} \\log_{{10}}(G)",
  f"z = {f(wn.weight[0],3)} + {f(wn.weight[1],3)} \\ln(1 + R_3) - {f(-wn.weight[2],3)} \\log_{{10}}(G)", "res_new/a2_weights.csv rows 1-3")
R(S23, f"The numbers {f(wo.weight[0],3)}, {f(wo.weight[1],3)} and {f(wo.weight[2],3)} are the weights.",
  f"The numbers {f(wn.weight[0],3)}, {f(wn.weight[1],3)} and {f(wn.weight[2],3)} are the weights.", "res_new/a2_weights.csv rows 1-3")
# Table 1
g_o, g_n = O["a3_table1_grid"], N["a3_table1_grid"]
labels = {150: "Wet (index 150, typical of a wet winter)", 30: "Medium (index 30)", 4: "Very dry (index 4, typical of August to October)"}
for i, G in enumerate((150, 30, 4)):
    ro = "| " + labels[G] + " | " + " | ".join(pc(g_o.iloc[i][c]) for c in ("rain_0", "rain_5", "rain_25")) + " |"
    rn = "| " + labels[G] + " | " + " | ".join(pc(g_n.iloc[i][c]) for c in ("rain_0", "rain_5", "rain_25")) + " |"
    R(S23, ro, rn, f"res_new/a3_table1_grid.csv row ground={G}")
# Table 2
lo_, ln_ = O["a4_levels"], N["a4_levels"]
cut = ["under 50%", "50% to 70%", "70% to 85%", "85% and over"]
for i in range(4):
    mk = lambda d: f"| {d.level[i]} | {cut[i]} | {d.tests[i]} | {pc(d.failed[i])} | {pc(d.far_over[i])} |"
    R(S23, mk(lo_), mk(ln_), f"res_new/a4_levels.csv row {i+1}")
# ---- 3.1
S31 = "3.1 Comparison with existing guidance"
t3o, t3n = O["a5_table3"], N["a5_table3"]
def t3(d, i, label):
    r = d.iloc[i]; return f"| {label} | {pc(r.caught)[:-1]} | {pc(r.false_alarms)[:-1]} | {f(r.auc,2)} |"
R(S31, t3(t3o, 3, "Three-day rain rule, 0.1 inch"), t3(t3n, 3, "Three-day rain rule, 0.1 inch"), "res_new/a5_table3.csv row 4")
R(S31, t3(t3o, 0, "Forecast at \"about 8 in 10\" or above"), t3(t3n, 0, "Forecast at \"about 8 in 10\" or above"), "res_new/a5_table3.csv row 1")
R(S31, t3(t3o, 1, "Forecast at \"about 6 in 10\" or above"), t3(t3n, 1, "Forecast at \"about 6 in 10\" or above"), "res_new/a5_table3.csv row 2")
R(S31, t3(t3o, 2, "The most recent result failed"), t3(t3n, 2, "The most recent result failed"), "res_new/a5_table3.csv row 3")
al_o, al_n = O["a5_adds_little"], N["a5_adds_little"]
def al(d, lev, rf): return d[(d.level == lev) & (d.recent_failed.astype(str) == str(rf))].failed.iloc[0]
def s_al(d): return (f"Among days the forecast put at \"about 9 in 10\", {pc(al(d,'About 9 in 10',False))} of tests failed when the most recent result had passed and "
                     f"{pc(al(d,'About 9 in 10',True))} when it had failed. Among \"about 4 in 10\" days, the figures were {pc(al(d,'About 4 in 10',False))} and {pc(al(d,'About 4 in 10',True))}.")
R(S31, s_al(al_o), s_al(al_n), "res_new/a5_adds_little.csv (level x recent result failed); 87.5% shown as 88%")
mo, mn = O["a5_matched_and_no_delay"], N["a5_matched_and_no_delay"]
def s_rain(t, m): return (f"It caught {pc(t.iloc[3].caught)} of the failures, because most failures came with no rain. At the same rate of false alarms, "
                          f"the forecast caught {pc(m.iloc[1].forecast_caught_highest)}.")
R(S31, s_rain(t3o, mo), s_rain(t3n, mn), "res_new/a5_table3.csv row 4; res_new/a5_matched_and_no_delay.csv row 2 (highest cut-off at the matched false alarms)")
def s_dw(so_): return (f"its ranking score was {'0.68' if so_ is so else f(so_.auc_dry,2)} on the {int(so_.dry_n)} tests with under 1 mm of rain and {f(so_.auc_wet,2)} on the {int(so_.wet_n)} with more.")
R(S31, s_dw(so), s_dw(sn), "res_new/scalars.csv auc_dry, auc_wet, dry_n, wet_n")
fo, fn = t3o.iloc[0].far_over_flagged, t3n.iloc[0].far_over_flagged
R(S31, f"flagged {fo}. The most recent result flagged 89", f"flagged {fn}. The most recent result flagged 89", "res_new/a5_table3.csv row 1, far_over_flagged")
# ---- 3.2
S32 = "3.2 Whether the stated chances matched what happened"
yo, yn = O["a2_a6_by_year"], N["a2_a6_by_year"]
def s_y(d): return "0.69, 0.79, 0.66, 0.65 and 0.77" if d is yo else ", ".join(f(v, 2) for v in d.auc_fail[:4]) + " and " + f(d.auc_fail.iloc[4], 2)
y_old_txt = ", ".join(f(v, 2) for v in yo.auc_fail[:4]) + " and " + f(yo.auc_fail.iloc[4], 2)
y_new_txt = ", ".join(f(v, 2) for v in yn.auc_fail[:4]) + " and " + f(yn.auc_fail.iloc[4], 2)
# the paper prints 0.79 for 2023 (0.7846 rounded twice via 0.785); use the paper's own text as the old string
y_old_txt = "0.69, 0.79, 0.66, 0.65 and 0.77"
R(S32, f"{y_old_txt} for 2022 to 2026", f"{y_new_txt} for 2022 to 2026", "res_new/a2_a6_by_year.csv auc_fail")
b1o, b1n = O["a6_table_B1"], N["a6_table_B1"]; b2o, b2n = O["a6_table_B2"], N["a6_table_B2"]
R(S32, f"fell from {pc(b1o.failed.iloc[0])} on the driest ground to {pc(b1o.failed.iloc[4])} on the wettest (Figure 3b). Sorted by rain over three days, it rose from {pc(b2o.failed.iloc[0])} with no rain",
  f"fell from {pc(b1n.failed.iloc[0])} on the driest ground to {pc(b1n.failed.iloc[4])} on the wettest (Figure 3b). Sorted by rain over three days, it rose from {pc(b2n.failed.iloc[0])} with no rain",
  "res_new/a6_table_B1.csv rows 1,5; res_new/a6_table_B2.csv row 1")
R(S32, f"(b) The {int(so.dry_n)} tests with under 1 mm of rain", f"(b) The {int(sn.dry_n)} tests with under 1 mm of rain", "res_new/scalars.csv dry_n (Figure 3 caption; the figure itself must be redrawn)")
# ---- 3.4 / D.4
pn = N["a10_after_fitted_record"]; po = O["a10_after_fitted_record"]
c7o = po.chance.iloc[-1]; c7n = pn.chance.iloc[-1]
R("3.4 Tests after the fitted record", f"the model gave its lowest level, {pc(c7o)}", f"the model gave its lowest level, {pc(c7n)}", "res_new/a10_after_fitted_record.csv last row (7 December)")
R("D.4 Tests after the fitted record", f"For Monday 7 December the model gives {pc(c7o)}", f"For Monday 7 December the model gives {pc(c7n)}", "res_new/a10_after_fitted_record.csv last row (7 December)")
# ---- 3.5
S35 = "3.5 Other checks"
R(S35, f"shrank from {f(wo.weight[2],2)} to {f(so.ground_w_with_season,2)} and stayed", f"shrank from {f(wn.weight[2],2)} to {f(sn.ground_w_with_season,2)} and stayed", "res_new/scalars.csv ground_w_with_season; res_new/a2_weights.csv row 3")
so_s, sn_s = O["a7_single_inputs_and_season"], N["a7_single_inputs_and_season"]
R(S35, f"(0.671 and 0.646, against {f(so.cv_fail,3)}). Forward in time they did about the same (0.689 and 0.683, against {f(so.fwd_fail,3)})",
  f"(0.671 and 0.646, against {f(sn.cv_fail,3)}). Forward in time they did about the same (0.689 and 0.683, against {f(sn.fwd_fail,3)})",
  "res_new/scalars.csv cv_fail, fwd_fail (base model only; the 0.671, 0.646, 0.689 and 0.683 belong to Part B)")
# ---- 4.3
R("4.3 What the pattern suggests about sources", f"199 (69%) had under 1 mm", f"{int(sn.dry_failed_n)} ({pc(sn.dry_failed_share_of_failed)}) had under 1 mm", "res_new/scalars.csv dry_failed_n, dry_failed_share_of_failed")
# ---- A.3 table
e_o, e_n = O["a11_table_A1"], N["a11_table_A1"]
PAPER_A1 = {"2000-2013": "| 2000-2013 | 640 | 9% | 0.75 | -0.04 | 0.68 |", "2014-2021": "| 2014-2021 | 382 | 35% | 0.71 | -0.43 | 0.62 |",
            "2022-2026": "| 2022-2026 | 243 | 62% | 0.77 | -1.36 | 0.73 |"}
for i, era in enumerate(("2000-2013", "2014-2021", "2022-2026")):
    r = e_n.iloc[i]
    new = f"| {era} | {int(r.tests)} | {pc(r.share_failing)} | {f(r.rain_w,2)} | {f(r.ground_w,2)} | {f(r.hidden_year_auc,2)} |"
    R("A.3 Why the model is built from tests since 2022", PAPER_A1[era], new,
      f"res_new/a11_table_A1.csv row {i+1} (regenerated from the database record; the paper's weights for this row are NOT reproduced by the database: see REPORT item 11)")
# ---- B.1
SB1 = "B.1 How the weights were found"
R(SB1, f"including the first, {f(wo.weight[0],3)},", f"including the first, {f(wn.weight[0],3)},", "res_new/a2_weights.csv row 1")
R(SB1, f"With no rain, {pc(b2o.failed.iloc[0])} of tests failed; with 40 mm or more over three days, every test did (Table B2). On days without rain, {pc(b1o.failed.iloc[0])} of tests failed on the driest ground and {pc(b1o.failed.iloc[4])} on the wettest (Table B1).",
  f"With no rain, {pc(b2n.failed.iloc[0])} of tests failed; with 40 mm or more over three days, every test did (Table B2). On days without rain, {pc(b1n.failed.iloc[0])} of tests failed on the driest ground and {pc(b1n.failed.iloc[4])} on the wettest (Table B1).",
  "res_new/a6_table_B2.csv row 1; res_new/a6_table_B1.csv rows 1,5")
R(SB1, f"between {f(wo.lo5[1],2)} and {f(wo.hi95[1],2)}, and the weight on the ground index between {f(wo.lo5[2],2)} and {f(wo.hi95[2],2)}.",
  f"between {f(wn.lo5[1],2)} and {f(wn.hi95[1],2)}, and the weight on the ground index between {f(wn.lo5[2],2)} and {f(wn.hi95[2],2)}.", "res_new/a2_weights.csv rows 2,3 (lo5, hi95)")
# ---- B.2
SB2 = "B.2 The two patterns, counted directly"
R(SB2, f"Of the 448 tests, {int(so.dry_n)} had under 1 mm of rain in the three days before. Sorted by the ground index, the share that failed fell from {pc(b1o.failed.iloc[0])} on the driest ground to {pc(b1o.failed.iloc[4])} on the wettest",
  f"Of the 448 tests, {int(sn.dry_n)} had under 1 mm of rain in the three days before. Sorted by the ground index, the share that failed fell from {pc(b1n.failed.iloc[0])} on the driest ground to {pc(b1n.failed.iloc[4])} on the wettest",
  "res_new/scalars.csv dry_n; res_new/a6_table_B1.csv rows 1,5")
names1 = ["Under 6 (driest)", "6 to 15", "15 to 40", "40 to 100", "100 and over (wettest)"]
for i in range(5):
    mk = lambda d: f"| {names1[i]} | {d.tests[i]} | {pc(d.failed[i])} | {pc(d.chance[i])} |"
    R(SB2, mk(b1o), mk(b1n), f"res_new/a6_table_B1.csv row {i+1}")
R(SB2, f"With {int(b1o.tests.min())} to {int(b1o.tests.max())} tests in a row", f"With {int(b1n.tests.min())} to {int(b1n.tests.max())} tests in a row", "res_new/a6_table_B1.csv tests column")
names2 = ["None", "Under 1 mm", "1 to 5 mm", "5 to 15 mm", "15 to 40 mm", "40 mm and over"]
for i in range(6):
    mk = lambda d: f"| {names2[i]} | {d.tests[i]} | {pc(d.failed[i])} | {pc(d.chance[i])} |"
    R(SB2, mk(b2o), mk(b2n), f"res_new/a6_table_B2.csv row {i+1}")
# ---- B.3
b3o, b3n = O["a6_B3_light_rain_thirds"], N["a6_B3_light_rain_thirds"]
def s_b3(s): return (f"{pc(s.b3_two_drier_failed)} of the tests in the two drier thirds failed ({int(s.b3_two_drier_tests)} tests), against {pc(s.b3_wettest_failed)} in the wettest third ({int(s.b3_wettest_tests)} tests)")
R("B.3 Reading the effect of dry ground", s_b3(so), s_b3(sn), "res_new/a6_B3_light_rain_thirds.csv; scalars.csv b3_*")
# ---- C.1 table / C.2
to = so_s.set_index("model").auc_fail; tn = sn_s.set_index("model").auc_fail
T_ = "rain + smooth season (in place of ground)"
R("C.2 The results (Table C1)", f"| Time of year, in place of the ground index | {f(to[T_],3)} against {f(to['rain + ground (base)'],3)}. |",
  f"| Time of year, in place of the ground index | {f(tn[T_],3)} against {f(tn['rain + ground (base)'],3)}. |", "res_new/a7_single_inputs_and_season.csv rows 3-4")
SC2 = "C.2 The results"
R(SC2, f"the ranking score was {f(so.cv_fail,3)} for the two-input model", f"the ranking score was {f(sn.cv_fail,3)} for the two-input model", "res_new/scalars.csv cv_fail (base model only)")
R(SC2, f"the three scored {f(so.fwd_fail,3)}, 0.689 and 0.683", f"the three scored {f(sn.fwd_fail,3)}, 0.689 and 0.683", "res_new/scalars.csv fwd_fail (base model only)")
R(SC2, f"did not help ({f(to['rain + ground + smooth season'],3)})", f"did not help ({f(tn['rain + ground + smooth season'],3)})", "res_new/a7_single_inputs_and_season.csv row 5")
R(SC2, f"shrinks from {f(wo.weight[2],2)} to {f(so.ground_w_with_season,2)}, and its 90% uncertainty range ({f(so.ground_w_with_season_lo,2)} to {f(so.ground_w_with_season_hi,2)})",
  f"shrinks from {f(wn.weight[2],2)} to {f(sn.ground_w_with_season,2)}, and its 90% uncertainty range ({f(sn.ground_w_with_season_lo,2)} to {f(sn.ground_w_with_season_hi,2)})",
  "res_new/scalars.csv ground_w_with_season (+_lo, _hi)")
# ---- C.3
c2o, c2n = O["a9_table_C2"], N["a9_table_C2"]
for i, fk in enumerate(("0.80", "0.85", "0.90", "0.95")):
    cols = [c for c in c2o.columns if c.startswith("slow_")]
    mk = lambda d: f"| {fk} | " + " | ".join(f(d.iloc[i][c], 3) for c in cols) + " |"
    R("C.3 How much the result depends on the model's settings", mk(c2o), mk(c2n), f"res_new/a9_table_C2.csv row fast={fk}")
wo9, wn9 = O["a9_windows"].set_index("setting").auc, N["a9_windows"].set_index("setting").auc
k1, ki = "rain window 1 days (index as in table)", "index not logged"
R("C.3 How much the result depends on the model's settings", f"the ranking score was {f(wo9[k1],3)}. With the day", f"the ranking score was {f(wn9[k1],3)}. With the day", "res_new/a9_windows.csv row 1")
R("C.3 How much the result depends on the model's settings", f"with the index entered as it is, {f(wo9[ki],3)}.", f"with the index entered as it is, {f(wn9[ki],3)}.", "res_new/a9_windows.csv row 7")
# ---- D.2
gs_o, gs_n = O["a8_group_scores"], N["a8_group_scores"]
gw_o, gw_n = O["a8_group_weights"], N["a8_group_weights"]
def sc(d, model, on): return d[(d.model == model) & (d.on == on)].auc_fail.iloc[0]
def d2a(d): return f"({f(sc(d,'pooled_no_group_term','county'),3)} against {f(sc(d,'county_only','county'),3)})"
def d2b(d): return f"({f(sc(d,'pooled_no_group_term','surfrider'),3)} against {f(sc(d,'surfrider_only','surfrider'),3)})"
SD2 = "D.2 One model for two groups' tests"
R(SD2, d2a(gs_o), d2a(gs_n), "res_new/a8_group_scores.csv (pooled_no_group_term vs county_only, on county)")
R(SD2, d2b(gs_o), d2b(gs_n), "res_new/a8_group_scores.csv (pooled_no_group_term vs surfrider_only, on Surfrider)")
def sf(d): r = d[(d.model == "pooled_with_surfrider_term") & (d.term == "surfrider term")].iloc[0]; return f"({f(r.weight,2)}, 90% range {f(r.lo5,2)} to {f(r.hi95,2)})"
R(SD2, sf(gw_o), sf(gw_n), "res_new/a8_group_weights.csv pooled_with_surfrider_term / surfrider term")
def sv(d): return f"(0.68 against {f(sc(d,'pooled_no_group_term','county'),2)})" if False else f"({f(sc(d,'pooled_no_group_term','surfrider'),2)} against {f(sc(d,'pooled_no_group_term','county'),2)})"
R(SD2, sv(gs_o), sv(gs_n), "res_new/a8_group_scores.csv (pooled_no_group_term, Surfrider vs county)")
# ---- Appendix F dry-day counts
SF = "F (dry-day counts)"
def f635(s): return f"{int(s.dry_n)} ({pc(s.dry_n/448)}) came with under 1 mm of rain in the previous three days, and {pc(s.dry_failed_n/s.dry_n)} of those failed. Dry days account for {int(s.dry_failed_n)} of the {int(s.failed_n)} failures ({pc(s.dry_failed_share_of_failed)})."
R(SF, f635(so), f635(sn), "res_new/scalars.csv dry_n, dry_failed_n, failed_n")

# ---- finish
out = []
for r in rows:
    if r["old"] == r["new"]:
        continue
    c = paper.count(r["old"])
    assert c == 1, (c, r["old"])
    out.append(r)
df = pd.DataFrame(out); df.insert(0, "id", [f"A{i+1:02d}" for i in range(len(df))])
df.to_csv(os.path.join(D, "replacements.csv"), index=False)
print(len(df), "replacement rows;", len(rows) - len(df), "unchanged after rounding (dropped)")
print([r["old"][:60] for r in rows if r["old"] == r["new"]])
