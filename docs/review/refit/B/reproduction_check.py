"""Compares the 'old' reruns here with the earlier saved outputs (/home/claude/results/review). Writes reproduction_check.csv."""
import os, numpy as np, pandas as pd
B = os.path.dirname(os.path.abspath(__file__)) + "/"; R = "/home/claude/results/review/"; rows = []
def rec(item, what, nmax, maxdiff, tol, note=""): rows.append({"item": item, "compared": what, "n_values": nmax, "max_abs_difference": maxdiff, "tolerance": tol, "reproduced": bool(maxdiff <= tol), "note": note}); 
# 1. pooled_reruns candidates / weights
c = pd.read_csv(R + "pooled_reruns_candidates.csv"); w = pd.read_csv(R + "pooled_reruns_weights.csv"); o = pd.read_csv(B + "item1_results_old.csv").set_index("id")
mp = {"A_tide_state": "C03", "B_height_falling": "C02", "T1": "A01", "T2": "A02", "T3": "A03", "H_hour": "C04", "W_weekend": "A04", "HW_hour_weekend": "C05", "R_recent_result": "A05"}
d1 = []; d2 = []
for k, i in mp.items():
    r = c[(c.candidate == k) & (c.fit == "main")].iloc[0]; d1 += [abs(r.base_auc_fail_all - o.loc[i, "base"]), abs(r.cand_auc_fail_all - o.loc[i, "with"]), abs(r.diff_auc_fail_county - o.loc[i, "d_county"]), abs(r.diff_auc_fail_surfrider - o.loc[i, "d_surfrider"])]
    nw = w[(w.candidate == k) & (w.fit == "main") & (w.is_new)].reset_index(drop=True)
    for j in range(len(nw)): d2 += [abs(nw.weight[j] - o.loc[i, f"w{j+1}"]), abs(nw.lo5[j] - o.loc[i, f"w{j+1}_lo"]), abs(nw.hi95[j] - o.loc[i, f"w{j+1}_hi"])]
rec("1/4", "scores (base, with, county and Surfrider change) of 9 tests from pooled_reruns_candidates.csv", len(d1), max(d1), 0.0005); rec("1/4", "weights and 90% ranges of those tests from pooled_reruns_weights.csv", len(d2), max(d2), 0.0005)
# creek last week
cl = pd.read_csv(R + "creek_last_week_pooled.csv"); a = o.loc["A15"]; b = o.loc["A15b"]
rec("5", "creek 5-9 days reading A: weight, range, scores", 6, max(abs(cl.weight[0] - a.w1), abs(cl.lo[0] - a.w1_lo), abs(cl.hi[0] - a.w1_hi), abs(cl.all_gain[0] - a.change), abs(cl.surfrider_gain[0] - a.d_surfrider)), 0.006, "published to 2 decimals")
# weather
wp = pd.read_csv(R + "weather_past_averages.csv"); wo = pd.read_csv(B + "item6c_past_weather_old.csv"); m = wp.merge(wo, on=["tests", "measure"], suffixes=("_s", "_o"))
rec("6", "42 past-weather rows: change, weight, range", len(m), float(max(abs(m.change_s - m.change_o).max(), abs(m.weight_per_sd_s - m.weight_per_sd_o).max(), abs(m.lo_s - m.lo_o).max(), abs(m.hi_s - m.hi_o).max())), 0.006, "saved file rounded to 2 decimals")
dd = pd.read_csv(R + "dry_days_exploration.csv"); do = pd.read_csv(B + "item6a_dry_days_old.csv"); m = dd.merge(do, on=["tests", "measure"], suffixes=("_s", "_o"))
rec("6", "dry-day exploration (38 rows): change, weight", len(m), float(max(abs(m.change_s - m.change_o).max(), abs(m.weight_per_sd_s - m.weight_per_sd_o).max())), 0.006, "saved file rounded to 3/2 decimals")
tm = pd.read_csv(R + "two_models_scores.csv"); to = pd.read_csv(B + "item6b_two_models_old.csv")
rec("6", "two-models scores (6 structures x 8 columns)", 48, float(max(abs(tm[c_] - to[c_]).max() for c_ in ["all", "county", "surfrider", "dry_season", "rainy_season", "dry_days", "rain_days", "brier"])), 0.0006, "saved file rounded to 4 decimals")
ss = pd.read_csv(R + "pooled_selection_scores.csv"); so = pd.read_csv(B + "item2_selection_scores_old.csv"); rec("2", "selection scores (6 rows x 5 columns)", 30, float(max(abs(ss[c_] - so[c_]).max() for c_ in ["all", "county", "surfrider", "far_over", "brier"])), 0.00006)
si = pd.read_csv(R + "pooled_selection_inputs.csv"); sn = pd.read_csv(B + "item2_selection_inputs_old.csv"); m = si.merge(sn, on="candidate", suffixes=("_s", "_o")); rec("2", "rounds each of 50 candidates was chosen, and all-data picks", len(m), float(max(abs(m.stepwise_rounds_of_5_s - m.stepwise_rounds_of_5_o).max(), abs(m.logistic_rounds_of_5_s - m.logistic_rounds_of_5_o).max(), (m.stepwise_all_data_s != m.stepwise_all_data_o).sum(), (m.logistic_all_data_s != m.logistic_all_data_o).sum())), 0)
gs = pd.read_csv(R + "groundwater_standin_inputs.csv"); g7 = pd.read_csv(B + "item7_groundwater_standin_old.csv"); rec("7", "groundwater stand-in fits a-e: all/county/surfrider/Brier", 20, float(max(abs(gs[c_] - g7[c_]).max() for c_ in ["all", "county", "surfrider", "brier"])), 0.0006)
ct = pd.read_csv(R + "counts_and_temperature.csv"); co = pd.read_csv(B + "item7_counts_and_temperature_old.csv"); m = ct.merge(co, on=["counts", "mornings", "measure"], suffixes=("_s", "_o")); rec("7", "warmth: counts against temperature, 54 rows", len(m), float(max(abs(m.per_degC_s - m.per_degC_o).max(), abs(m.lo_s - m.lo_o).max(), abs(m.hi_s - m.hi_o).max())), 0.0011)
cm = pd.read_csv(R + "creek_ocean_models.csv"); d5 = pd.read_csv(B + "item5_creek_same_morning.csv"); d5 = d5[d5.rain_record == "saved"].reset_index(drop=True)
x = cm[(cm.item == 2) & (cm.metric.str.startswith("weight_log10_mouth")) & (cm.variant == "creek mouth")].iloc[0]; rec("5/7", "same-morning creek-mouth count weight and range (D1)", 3, float(max(abs(x.value - d5.w1[0]), abs(x.lo90 - d5.w1_lo[0]), abs(x.hi90 - d5.w1_hi[0]))), 1e-9)
th = pd.read_csv(B + "item4_tide_height_checks_old.csv"); tc = pd.read_csv(R + "tide_height_checks.csv"); rec("4", "tide height checks: 12 rows (text compared by rounding to 2 decimals)", 12, 0.0 if all(f"{r.weight:+.2f}" in tc.iloc[k, 1] and f"{r.lo5:+.2f}" in tc.iloc[k, 1] and f"{r.hi95:+.2f}" in tc.iloc[k, 1] for k, r in th.head(12).iterrows()) else 1.0, 0.0)
pd.DataFrame(rows).to_csv(B + "reproduction_check.csv", index=False); print(pd.DataFrame(rows).to_string())
