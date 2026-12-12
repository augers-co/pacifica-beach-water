# Checks asked for by the expert reviewer

Set down on 12 December 2026, before any of them was run. Plan by Claude Fable 5.2. To be run by Claude Sonnet 5.5; main figures then recomputed with separate code by Claude Fable 5.2.

Background: three fresh-eyes reviews of the restructured paper (`docs/review/reviewer-discussion-2026-12-12.md`). The research expert asked for the checks below. None of them changes the model. Each changes only what the paper may say.

Data: the 448 fitted tests in `docs/review/pooled_reruns_tests.csv` (columns `date, group, result, failed, far_over, rain3, ground, base_hidden_year_chance`); the database `data/pacifica.db` (`weather_daily`, `rain_hourly`, `ceden_raw`, `bwtf_lindamar`); for check 6, the table of candidate inputs for the county's tests used by the earlier pass-mark run (`rule_frames.pkl`, key "County beach (LM5), enterococcus") and that run's script `searcy_recipe.py`.

The model throughout: chance of failing = logistic(a + b·ln(1 + rain3) + c·log10(max(ground, 1))), fitted without penalty. "Cross-validated" means each calendar year 2022 to 2026 hidden in turn, the model fitted to the other four, predictions for the five hidden years pooled. Ranking score = area under the ROC curve.

## 1. Ranking score year by year

From the cross-validated chances already in the table: the ranking score for "fail" and for "far over" in each of the five years, with the number of tests and of failures. Also the plain mean of the five yearly scores, to set beside the pooled 0.708. Also the pooled score on the 331 tests with rain3 under 1 mm, and on the 117 with 1 mm or more.

Reading: reported whatever it shows. If any year is under 0.60, the paper says so in the body.

## 2. The most recent result, with no allowance for publication

The paper's comparison takes the most recent creek-mouth test by either group sampled 2 to 14 days before. The published study's "current method" uses the previous sample with no delay. Build the list of all creek-mouth enterococcus tests by both groups from the database, and first confirm it reproduces the table's `last_result_2to14d_as_written` (report the share that match). Then compute, for each of the 448 tests:

- (a) the most recent test by either group sampled 1 to 14 days before;
- (b) the previous test by the same group, however old (the study's version).

For each, and for the 2-to-14-day version as a check: the ranking score of that result's count; the share of failures caught and of false alarms when a day is flagged if that result was over 104; and the share of failures the model catches with its cut-off set so that its false alarms are as close as possible to the rule's without exceeding them. All on the tests where the rule exists; report how many.

Reading: reported whatever it shows. The paper states both the delayed and the undelayed comparison.

## 3. How the score depends on choices made by judgment

Rebuild the ground index from `weather_daily` with: fast store keeping 0.80, 0.85, 0.90 or 0.95 a day; slow store keeping 0.95, 0.96, 0.97, 0.98 or 0.99 a day; transfer 0.10 throughout. First confirm that 0.90 and 0.97 reproduce the table's `ground` (and that the three-day sum reproduces `rain3`); stop and report if they do not. Then the cross-validated ranking score for each of the 20 pairs.

Separately, with the index as it is: the rain window as the test day alone, or the test day plus the 1, 2 (the model), 4 or 6 days before. And with the model's window and index: rain entered as it is, not through a logarithm; the index entered as it is, not through a logarithm.

Report the whole grid, not the best cell.

Reading: if the model's own settings are within 0.01 of the best cell, the paper says the result does not depend on fine choices. If some cell is more than 0.01 better, the paper reports it as a lead and says the model's settings were not the best available.

## 4. Are the rain record's days local days?

Sum `rain_hourly` into days two ways, by UTC date and by Pacific date, for 2022 to 2026, and compare each with `weather_daily`. Report which matches, how closely, and on how many days. If the hourly table's own clock cannot be established, say so.

Reading: if the daily record is in UTC days, the paper says so, and says that "rain on the day" then covers 4 or 5 p.m. the day before to 4 or 5 p.m. on the day.

## 5. Laboratory method

From `ceden_raw`: the method name recorded for enterococcus at Linda Mar Beach #5, by year. Reported as found.

## 6. The published pass mark, eased as the study eased it

What the study did (Searcy et al. 2018, pp. 635-637): for three models at two beaches that could not reach a specificity of 0.85, the specificity condition was reduced to "match or exceed that of the current method in both calibration and validation". The sensitivity conditions are taken here to have stayed (above 0.30, and at least 0.10 above the current method's). The earlier run in this project read the easing differently (sensitivity at least the current method's, specificity still above 0.85), so the study's version has not been run.

Run, on the county's tests only, starting from a copy of the earlier script and changing only what is listed:

- Models: the two-input equation; the study's tuned stepwise linear regression; the study's logistic regression with forward selection. Each without recent bacteria results as inputs, and the two selected models also with them.
- Scopes: the study's (April to October, dry days) and this paper's (all year). Periods: 2015 onward and 2022 onward.
- Current method: the previous test in the county's record, with no delay, as in the earlier run.
- Splits, in the study's order: last season kept back; last two seasons kept back; random 75/25, 70/30 and 60/40, 20 repeats each.
- Tuning under the eased rule: on the build rows, the cut-off (or the linear model's multiplier) that gives the most failures caught while the share of passing tests not flagged is at least the current method's on those rows. That cut-off is then fixed and applied to the kept-back rows.
- A model passes a split only if, on the build rows and on the kept-back rows alike: it catches more than 30% of failures, it catches at least 10 percentage points more than the current method on the same rows, and its specificity is at least the current method's on the same rows.

Also rerun the full pass mark unchanged, as a recomputation of the paper's existing table (the two-input equation should give about 0.41 / 0.83 on random 75/25 splits and 0.44 / 0.81 with 2025-26 kept back, all year, 2022 onward).

Report, for every model, scope, period and split: the model's and the current method's sensitivity and specificity on build and kept-back rows; pass or fail; and for the random splits the number of the 20 repeats that pass.

Reading, fixed in advance. The headline case is the two-input equation, all year, 2022 onward.

- "Meets the eased pass mark" may be said only if it passes with the last season kept back, passes with the last two seasons kept back, and passes in at least 15 of 20 repeats of each random split.
- If it passes some and not others, the paper says "meets it on some ways of dividing the data and not others" and gives the count.
- Whatever the result, the paper says that the eased rule compares a model with current practice at a beach where current practice has few passing days to get right, and is a weak bar.
- The forecast continues to give levels of risk in either case.
