#!/usr/bin/env python3
"""Writes side_by_side.csv: paper figure, reproduced from the as-fitted table, regenerated on the current record."""
import os, sys
import pandas as pd
D = os.path.dirname(os.path.abspath(__file__))
L = lambda k, n: pd.read_csv(os.path.join(D, k, n + ".csv"), keep_default_na=False)
so, sn = [L(k, "scalars").set_index("name").value for k in ("res_old", "res_new")]
rows = []
def add(item, q, paper, o, n): rows.append(dict(item=item, quantity=q, paper_prints=paper, reproduced_from_as_fitted=o, current_record=n))
wo, wn = L("res_old", "a2_weights"), L("res_new", "a2_weights")
for i, nm in enumerate(["intercept", "rain", "ground"]):
    add(2, f"weight, {nm}", ["2.055", "0.617", "-1.227"][i], round(wo.weight[i], 4), round(wn.weight[i], 4))
    add(2, f"90% range, {nm}", ["", "0.46 to 0.80", "-1.58 to -0.93"][i], f"{wo.lo5[i]:.3f} to {wo.hi95[i]:.3f}", f"{wn.lo5[i]:.3f} to {wn.hi95[i]:.3f}")
for k, p in [("cv_fail", "0.71 (0.708)"), ("cv_far", "0.76"), ("fwd_fail", "0.68"), ("fwd_far", "0.75"), ("brier", ""), ("auc_range_lo", "0.67"), ("auc_range_hi", "0.75"),
             ("auc_dry", "0.68"), ("auc_wet", "0.75"), ("dry_n", "331"), ("wet_n", "117"), ("shuffle_max", "never above 0.57"),
             ("ground_w_with_season", "-0.95"), ("ground_w_with_season_lo", "-1.74"), ("ground_w_with_season_hi", "-0.28"),
             ("n_r3gt10_G_lt25", "6"), ("n_r3gt10_G_lt50", "13"), ("n_r3_gt75", "1"), ("rule_auc_447_r3", "0.59"), ("last_auc_447", "0.54"), ("fc_auc_447", "0.71"),
             ("grid_min_other", "0.68"), ("grid_max_other", "0.71"), ("grid_best_minus_own", "no more than 0.001")]:
    add("2/3/5/7/9", k, p, round(so[k], 4), round(sn[k], 4))
for nm in ("a2_a6_by_year", "a4_levels", "a3_table1_grid", "a6_table_B1", "a6_table_B2", "a7_single_inputs_and_season", "a9_table_C2", "a9_windows", "a11_table_A1", "a11_thirds", "a11_earlier_years_check", "a10_after_fitted_record"):
    o, n = L("res_old", nm), L("res_new", nm)
    for c in n.columns:
        if pd.api.types.is_numeric_dtype(n[c]) and pd.api.types.is_numeric_dtype(o[c]):
            for i in range(len(n)):
                lab = "/".join(str(n[x].iloc[i]) for x in n.columns[:2] if not pd.api.types.is_numeric_dtype(n[x]) or x in ("year", "ground", "fast_keeps"))
                add(nm, f"{c} [{lab or i}]", "", round(float(o[c].iloc[i]), 4), round(float(n[c].iloc[i]), 4))
pd.DataFrame(rows).to_csv(os.path.join(D, "side_by_side.csv"), index=False)
print(len(rows))
