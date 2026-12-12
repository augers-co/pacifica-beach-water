"""Builds replacements.csv; checks each old string occurs exactly once in the current paper file."""
import csv, os
B = os.path.dirname(os.path.abspath(__file__)) + "/"
paper = open("/mnt/user-data/outputs/site-src/paper/linda-mar-forecast-method.md").read()
R = [
("3.5 Other checks", "(0.671 and 0.646, against 0.708). Forward in time they did about the same (0.689 and 0.683, against 0.683).", "(0.681 and 0.660, against 0.709). Forward in time one scored a little higher and one a little lower (0.697 and 0.671, against 0.684).", "item2_selection_scores_new.csv rows 'hidden year' and 'forward'; item2_selection_detail_new.json"),
("3.5 Other checks", "shrank from -1.23 to -0.95 and stayed", "shrank from -1.24 to -0.96 and stayed", "item8_season_ground_weight_new.csv row 1 (overlaps Part A, time-of-year results)"),
("C.1 The rule", "each gave +0.004 alone, and +0.003 together", "each gave +0.004 alone, and +0.002 together", "item3_simulations_new.csv rows 'paired redraws' (height 0.0035, T1 0.0041, height+T1 0.0023)"),
("C.2 The results", "the ranking score was 0.708 for the two-input model, 0.671 for stepwise selection and 0.646 for logistic selection. Tested only forward in time (2024 to 2026), the three scored 0.683, 0.689 and 0.683.", "the ranking score was 0.709 for the two-input model, 0.681 for stepwise selection and 0.660 for logistic selection. Tested only forward in time (2024 to 2026), the three scored 0.684, 0.697 and 0.671.", "item2_selection_scores_new.csv rows 1-6"),
("C.2 The results (Table C1)", "| Time of year, in place of the ground index | 0.687 against 0.708. |", "| Time of year, in place of the ground index | 0.688 against 0.709. |", "item1_results_new.csv row B01"),
("C.2 The results (Table C1)", "| +0.003. A finding. |", "| +0.002. |", "item1_results_new.csv row A07 (weight 0.22, 90% range -0.01 to 0.47: now includes zero, so no longer a finding)"),
("C.2 The results (Table C1)", "| -0.001 and -0.006 (397 and 398 tests). |", "| -0.002 and -0.006 (397 and 398 tests). |", "item1_results_new.csv rows A02, A03"),
("C.2 The results (Table C1)", "+0.002 (141 tests). Surfrider's tests scored 0.03 lower.", "+0.004 (141 tests). Surfrider's tests scored 0.01 lower.", "item1_results_new.csv row A15 (change 0.0038; Surfrider -0.0124)"),
("C.2 The results (Table C1)", "-0.002, -0.005 and -0.002 (411 tests;", "-0.002, -0.005 and -0.001 (411 tests;", "item1_results_new.csv rows A09, A10, A11"),
("C.2 The results (Table C1)", "Hourly rain 0.722 against 0.726.", "Hourly rain 0.722 against 0.728.", "item5b_hourly_rain_new.csv rows 1 and 2"),
("C.2 The results", "(Table C1), and adding the time of year to it did not help (0.693).", "(Table C1), and adding the time of year to it did not help (0.694).", "item8_season_ground_weight_new.csv score_rain_ground_season (overlaps Part A)"),
("C.2 The results", "With both in the equation, the weight on the ground index shrinks from -1.23 to -0.95, and its 90% uncertainty range (-1.74 to -0.28) still excludes zero.", "With both in the equation, the weight on the ground index shrinks from -1.24 to -0.96, and its 90% uncertainty range (-1.75 to -0.29) still excludes zero.", "item8_season_ground_weight_new.csv row 1 (overlaps Part A)"),
("C.2 The results", "(90% range -0.78 to -0.13, on the 438 tests with a usable sampling time)", "(90% range -0.79 to -0.12, on the 438 tests with a usable sampling time)", "item4_tide_height_checks_new.csv row 'all usable tests'; item1_results_new.csv row C01"),
("C.2 The results", "(0.32, 90% range -0.24 to 0.96)", "(0.29, 90% range -0.26 to 0.92)", "item1_results_new.csv row A15"),
("C.2 The results", "the volunteer gauge recorded 93.5 mm and the reconstruction 14.4 mm.", "the volunteer gauge recorded 93.5 mm and the reconstruction 14.1 mm.", "refit/pooled_tests.csv row 2024-11-25 (rain3 14.1; earlier table 14.4)"),
("C.2 The results", "the score was no better (0.705 against 0.708).", "the score was no better (0.705 against 0.709).", "item1_results_new.csv row B04"),
("C.3 How much the result depends on the model's settings", "and with the index entered as it is, 0.701.", "and with the index entered as it is, 0.700.", "item8_c3_windows_new.csv row 'index not through a logarithm' (Part A may also cover C.3)"),
("F.5 Why failures are most common on dry ground", "On the 331 dry-day tests, 60% failed when that flow was above normal for the date and 60% when it was below.", "On the 330 dry-day tests, 60% failed when that flow was above normal for the date and 60% when it was below.", "item7_dry_day_shares_new.csv (244 above normal 59.8%; 86 below 60.5%)"),
("F.5 Why failures are most common on dry ground", "(-0.22, 90% range -0.71 to 0.27)", "(-0.23, 90% range -0.73 to 0.26)", "item7_groundwater_standin_new.csv row d; item1_results_new.csv row A13"),
]
rows = []
for k, (where, old, new, src) in enumerate(R, 1):
    assert paper.count(old) == 1, (k, paper.count(old), old)
    rows.append({"id": f"B{k:02d}", "where": where, "old": old, "new": new, "source": src})
with open(B + "replacements.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "where", "old", "new", "source"]); w.writeheader(); w.writerows(rows)
print(len(rows), "rows written; all old strings occur exactly once")
