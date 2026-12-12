# Post-review checks: report

Run 12 Dec 2026 in the cloud workspace, scripts run with `python3 -I`. All scripts and CSVs are in `/mnt/user-data/outputs/docs/review/post-review/`. Input files were not modified.

Preliminary: refitting the unpenalised logistic model (statsmodels Logit, hidden year 2022..2026) on the table's own `rain3` and `ground` reproduces `base_hidden_year_chance` to 3e-16 (max difference). Pooled AUC for `failed` = 0.708 (0.7078). (In check1_per_year.py.)

## Check 1. Ranking score by year
Script `check1_per_year.py`, table `check1_per_year.csv`. AUC from the stored cross-validated chances.

| Year | Tests | Failed | Far over | AUC fail | AUC far over |
|---|---|---|---|---|---|
| 2022 | 99 | 67 | 31 | 0.687 | 0.742 |
| 2023 | 97 | 61 | 23 | 0.785 | 0.780 |
| 2024 | 89 | 62 | 25 | 0.664 | 0.758 |
| 2025 | 88 | 56 | 30 | 0.653 | 0.711 |
| 2026 | 75 | 43 | 14 | 0.765 | 0.827 |
| Mean of five yearly scores | | | | 0.711 | 0.763 |
| Pooled, all 448 | 448 | 289 | 123 | 0.708 | 0.757 |
| Pooled, rain3 < 1 mm | 331 | 199 | 64 | 0.675 | 0.675 |
| Pooled, rain3 >= 1 mm | 117 | 90 | 59 | 0.745 | 0.786 |

Reading rule: no yearly "fail" score is under 0.60 (lowest 0.653, 2025; lowest far-over 0.711). Departures: none. Nothing surprising, except that the low-rain-day score (0.675) is clearly below the wet-day score (0.745).

## Check 2. Most recent result, with and without delay
Script `check2_recent_result.py`; outputs `check2_recent_result.csv`, `check2_per_test.csv`, `check2_test_list.csv` (1,742 creek-mouth enterococcus tests: 1,265 county LM5, 477 Surfrider).

Test list: county = `ceden_raw` StationCode 'Linda Mar Beach #5', Analyte Enterococcus; Surfrider = `bwtf_lindamar` site 'Linda Mar Beach/San Pedro Creek' (the coalition sites, e.g. "Creek Mouth - LM Water Quality Coalition", were not included; my choice of site, based on it matching the table's Surfrider results on 205 of 206 days). Two group-days have two samples; the first row in database order is used, which is what the table does (2022-10-20: 134, not 52).

Reproduction of `last_result_2to14d_as_written`: 448 of 448 match (100%); ages also match 448/448. Two tests have both groups sampled on the most recent day; I took the larger result for those (assumption; the "first" and "max" rules both gave 448/448, "last"/mean/min gave 447).

Failure = result over 104. "False-alarm share" = share of non-failing tests flagged. Model cut-off chosen on the same tests to maximise failures caught with false-alarm share not above the rule's.

| Version | Tests | Failed | AUC of count | Rule: failures caught | Rule: false alarms | Model: failures caught at matched false alarms |
|---|---|---|---|---|---|---|
| (a) Either group, 1 to 14 d before | 447 | 288 | 0.549 | 68% | 60% | 86% |
| (b) Previous test, same group, any age | 448 | 289 | 0.541 | 67% | 60% | 86% |
| Check: 2 to 14 d (as in table) | 447 | 288 | 0.544 | 68% | 60% | 86% |

Model's false-alarm share is identical to the rule's in each row (exact match was possible). Observations: (a) gives the same tests and numbers as the 2-to-14-day version (1-day-old samples never change the choice here, beyond the one test with no prior result in range); rule AUCs are only 0.54 to 0.55. The model's AUC on the same tests is 0.707 (a, 2-14), 0.708 (b).

## Check 3. Dependence on judgment choices: STOPPED at the reproduction gate
Script `check3_choices.py` (reproduction test only); `check3_reproduction_differences.csv` lists rows that differ.

I rebuilt F and G from 1998 as specified. My rebuilt index equals `rain_context.ground_idx` on the test day exactly (max difference 0.0), so the alignment (through the day before, row dated D) is right. Against the table:
- `ground`: max absolute difference 0.375, max relative 1.64%; 1 of 448 rows is over 1% (2024-11-04), 38 are over 0.1%.
- `rain3`: 28 of 448 rows differ (max 3.3 mm; 26 differ by more than 1%; for example 2026-02-23 table 0.4 mm, database 3.1 mm). Shifting the window by 1 or 2 days explains 0 to 1 of those 28 rows. `weather_daily` equals the UTC-day sum of `rain_hourly` exactly (check 4), so the hourly table does not explain it either.

The table was apparently built from a rain record that differs on those days from the current `weather_daily` (cause not determined). The plan says to stop if the table cannot be reproduced after working out alignment; I stopped. The 20-pair grid, the rain-window variants and the no-logarithm variants were not run. Note the table's own `base_hidden_year_chance` is reproduced exactly from the table's `ground`/`rain3` (above), so the model result itself is not in question; only a rebuild from the database cannot reproduce the inputs on 28 rows.

## Check 4. Are the rain days local days?
Script `check4_rain_clock.py`; `check4_rain_clock.csv`.

`weather_daily` was compared with `rain_hourly` summed by day, 2022-01-01 to 2026-12-07 (1,802 days, no gaps or duplicates in the hourly table):

| Hourly clock read as | Days exactly equal | Max abs diff | Wet days disagreeing | Corr |
|---|---|---|---|---|
| UTC, summed by UTC date | 1802 of 1802 (100%) | 0.0 mm | 0 | 1.000 |
| UTC, summed by Pacific date | 1353 of 1802 (75%) | 61.2 mm | 126 | 0.814 |

The daily record equals the hourly table summed by the hourly table's own calendar date, to the last digit, in every year. The hourly timestamps carry no time-zone marker ('2015-01-01T00:00'), so the hourly table's own clock cannot be established from the database. If its clock is UTC (not shown by anything in the database), the daily record is in UTC days. If instead the hourly clock were already Pacific, the daily record would be Pacific days and the reading rule would not apply. Reported as found; I did not look outside the database.

## Check 5. Laboratory method
Script `check5_method.py`; `check5_method_by_year.csv`. Enterococcus at Linda Mar Beach #5: method recorded as Enterolert in every year, 2000 to 2026, all 1,270 rows (none blank). The recorded lab agency changes from HDCSMEH (2000 to 2025) to SMCL in 2026 (41 rows, 2026-01-05 to 2026-10-19), with the method name unchanged.

## Check 6. Published pass mark, eased as the study eased it
Script `check6_eased_pass_mark.py` (edited copy of `searcy_recipe.py`); log `check6_run.log` (includes the original rule's full tables); `check6_all_rows.csv` (every model, scope, period, split and seed, build and kept-back sensitivity and specificity for the current method, the eased tuning and the original tuning); `check6_summary.csv`.

Run on the county tests only, 2 workers. All earlier deviations D1 to D13 kept (season = calendar year, last season = 2026 partial to October; median fill; D3 logs; D4 bacteria set; D5 stepwise; D6 tuning ties; D7 BLR; D8 splits; D9 current method = previous test in the full 573-row record; D13 NaN = fail). New: N1 the eased tuning/pass (ties: highest specificity, cut midway; >= comparisons with a 1e-12 tolerance); N2 the original rule is recomputed from the same fitted scores; N3 the earlier extra scope A0 is not run, only scopes A and B, as the plan lists (fits are shared between the two rules, N4). Scopes: A = April to October, rain3 under 2.5 mm; B = all year; periods 2015 onward and 2022 onward.

### Headline case: two-input equation, all year, 2022 onward (eased rule)

| Split | Result |
|---|---|
| Last season kept back (2026; 202 build, 41 kept) | PASS |
| Last two seasons kept back (2025-26; 153 build, 90 kept) | FAIL |
| Random 75/25 | 10 of 20 pass |
| Random 70/30 | 9 of 20 pass |
| Random 60/40 | 4 of 20 pass |

Sensitivity / specificity (build, kept-back); random splits are means over the 20 repeats.

| Split | Current method build | Current method kept | Model build | Model kept |
|---|---|---|---|---|
| Last season | 0.685 / 0.444 | 0.500 / 0.476 | 0.815 / 0.444 | 0.850 / 0.524 |
| Last two seasons | 0.706 / 0.431 | 0.562 / 0.476 | 0.863 / 0.431 | 0.792 / 0.452 |
| Random 75/25 | 0.665 / 0.460 | 0.646 / 0.433 | 0.831 / 0.479 | 0.825 / 0.442 |
| Random 70/30 | 0.663 / 0.457 | 0.654 / 0.441 | 0.834 / 0.476 | 0.820 / 0.435 |
| Random 60/40 | 0.667 / 0.460 | 0.650 / 0.440 | 0.831 / 0.478 | 0.833 / 0.438 |

Why the last-two-seasons case fails: the model's kept-back sensitivity (0.792) is 0.229 above the current method's (0.562), which is fine, but its kept-back specificity (0.452) falls below the current method's (0.476). In the random splits, the kept-back specificity condition (model at least equal to the current method) holds in 13, 12 and 7 of 20 repeats (75/25, 70/30, 60/40), and the sensitivity condition (at least 0.10 above the current method) in 16, 16 and 17 of 20; so specificity is the binding condition.

Reading rule applied: it does not pass the last-two-seasons split and passes fewer than 15 of 20 in every random split, so "meets the eased pass mark" may not be said. It passes some ways of dividing the data and not others: "meets it on some ways of dividing the data and not others", with the counts above (last season yes; last two seasons no; 10, 9 and 4 of 20). The paper also says that the eased rule compares a model with current practice at a beach where current practice has few passing days to get right (here, 2022 onward, the current method has specificity of only about 0.43 to 0.48), and is a weak bar. The forecast continues to give levels of risk in either case.

### Other models and scopes (eased rule): passes, last season / last two seasons / 75-25 / 70-30 / 60-40 (random counts of 20)

| Scope, period | TWO | MLR | BLR | MLR+bac | BLR+bac |
|---|---|---|---|---|---|
| A, 2015 on | n/n/0/0/0 | n/n/6/8/6 | n/n/6/4/4 | n/n/3/5/6 | n/n/5/6/5 |
| A, 2022 on | n/n/3/3/3 | n/n/0/1/1 | n/n/5/2/3 | n/n/5/3/3 | n/n/4/2/1 |
| B, 2015 on | n/n/0/3/0 | n/n/5/7/5 | n/n/4/2/6 | n/n/6/3/3 | n/n/1/4/2 |
| B, 2022 on | Y/n/10/9/4 | Y/n/9/7/7 | Y/n/7/5/2 | Y/n/8/9/5 | n/n/4/2/3 |

(Y = pass, n = fail.) No model, scope or period passes the last two seasons, and none reaches 15 of 20 in any random split. Full sensitivity/specificity for every cell is in `check6_summary.csv`.

### Rerun of the unchanged pass mark (two-input equation, all year, 2022 onward)
Reproduced. Random 75/25, mean of 20 repeats, kept-back sensitivity/specificity: 0.408 / 0.834 (about 0.41 / 0.83); 2025-26 kept back: 0.438 / 0.810 (about 0.44 / 0.81). Strict pass: 0 of 20 in each random split; last season kept back: 0.250 / 0.905, fail; last two seasons: fail. Other unchanged-rule results are in `check6_run.log`.

### Things to note
- The last-season kept-back set has only 41 tests (20 failures; 2026 is partial); eased pass there rests on small numbers.
- Eased tuning on build rows pushes the cut-off so the model's build specificity equals the current method's (0.43 to 0.48), so the kept-back specificity comparison is close to a coin toss, which is why the pass count is so mixed.

## Files created
All in `/mnt/user-data/outputs/docs/review/post-review/`: REPORT.md; check1_per_year.py, check1_per_year.csv; check2_recent_result.py, check2_recent_result.csv, check2_per_test.csv, check2_test_list.csv; check3_choices.py, check3_reproduction_differences.csv; check4_rain_clock.py, check4_rain_clock.csv, check4_utc_mismatch_days.csv (empty: no mismatches); check5_method.py, check5_method_by_year.csv; check6_eased_pass_mark.py, check6_run.log, check6_all_rows.csv, check6_summary.csv.

## Addendum: recomputation by Claude Fable 5.2, 12 December 2026

Separate code, written without reference to the scripts above, run in the Claude Science tools.

- **Check 1.** Yearly ranking scores for "fail": 0.687, 0.785, 0.664, 0.653, 0.765; mean 0.711; pooled 0.708. Under 1 mm of rain: 0.675 (331 tests); 1 mm or more: 0.745 (117). Agrees with the run above to three decimals.
- **Check 2.** Most recent result 1 to 14 days before: ranking score 0.549, failures caught 68%, false alarms 60%, model catches 86% at the same false alarms. Previous test by the same group: 0.541, 67%, 60%, 86%. Agrees. (This recompute's list of Surfrider tests also took in two other Linda Mar sites by mistake; the 2-to-14-day check still matched the table on 447 of 447, and the figures agree with the run above, which used the creek-mouth site only.)
- **Check 6, two-input equation, all year, 2022 onward.** Eased rule: passes with 2026 kept back (kept-back sensitivity / specificity 0.85 / 0.52 against the current method's 0.50 / 0.48); fails with 2025-26 kept back (0.79 / 0.45 against 0.56 / 0.48). Random divisions with different seeds: 2, 6 and 9 passes of 20 (75/25, 70/30, 60/40), 17 of 60 in all, against 23 of 60 above. Mean kept-back figures agree (about 0.81 / 0.47 against 0.66 / 0.46). Full pass mark: 0 of 60 random divisions; 0.41 / 0.84 on random 75/25; 0.44 / 0.81 with 2025-26 kept back. Agrees with the paper's table.
- **Check 3, run once by Fable only.** The planned run stopped at its reproduction check, as the plan required. Fable had already run the grid before that report arrived, using a rebuilt index that matches the table's to a median of 0.01% and a maximum of 1.6%. Ranking scores for fast-store rates 0.80 / 0.85 / 0.90 / 0.95 (rows) and slow-store rates 0.95 / 0.96 / 0.97 / 0.98 / 0.99 (columns): 0.698 0.704 0.707 0.705 0.691; 0.701 0.703 0.707 0.705 0.690; 0.703 0.707 0.708 0.705 0.689; 0.709 0.709 0.707 0.700 0.680. Rain window, using the rain record as it now stands: 1 day 0.695; 2 days 0.708; 3 days 0.709; 5 days 0.685; 7 days 0.670. Rain not through a logarithm 0.704; index not through a logarithm 0.701. Because this departs from the plan's stop rule, the paper reports these as a single run.
- **Check 4, settled outside the database.** `pipeline/fetch.py` and `pipeline/fetch_covariates.py` both request the rain record with the time zone America/Los_Angeles, so the days are Pacific days.
- **Open point.** On 28 of the 448 tests the table's three-day rain differs from the database as it now stands, by up to 3.3 mm. Not traced. To be settled when the live pipeline is updated to this model.

## Addendum 2: the rain difference traced (Claude Fable 5.2, 12 December 2026)

All 28 differing tests are the county's. In `pooled_reruns_tests.csv` the county rows' three-day rain equals the column `s3` of the earlier candidate-input table (`rule_frames.pkl`, from the session backup of 19 November 2026) on 243 of 243 rows; the Surfrider rows equal the current `weather_daily` on 205 of 205. So the fitted table mixes two downloads of the rain record. Why the earlier download's daily values differ from the current ones on some days (for example 3 January 2022: 1.7 mm then, 2.0 mm now) is not traced.

Refitted with the current record for all 448 tests (rain from `weather_daily`, index from `rain_context`): weights 2.066, 0.628, -1.239 (as fitted: 2.055, 0.617, -1.227); cross-validated ranking score 0.7090 for "fail" and 0.7580 for "far over" (0.7078 and 0.7571); five tests change level; share failing by level 42%, 59%, 78%, 87% (89% as fitted); largest change in any test's chance 0.16. One run, not recomputed. The fix is to rebuild the table from the current record and regenerate every figure in the paper from it.
