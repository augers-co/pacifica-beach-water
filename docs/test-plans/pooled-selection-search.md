# Test plan: automatic selection from 50 candidate inputs, on the pooled tests

Written 11 December 2026, before any of the results below were computed.

## Question

If the inputs are chosen automatically from every candidate that can be known
ahead of time, does the resulting model forecast the pooled creek-mouth tests
better than the two-input model (rain over three days and the ground index)?

## Tests used

The county's and Surfrider's creek-mouth enterococcus tests from 1 January
2022 to 19 October 2026, pooled (448 expected: 243 and 205), with the
candidate inputs as built for each test day in
`forecast_lab/rule_frames.pkl` (frames "County beach (LM5), enterococcus" and
"Surfrider creek mouth, enterococcus"). If the pooled set differs from the 448
used elsewhere, the difference is reported before anything else.

## Candidates

The same 50 as in the search on the county's tests
(`forecast_lab/select_v02.py`): 23 rain measures, 11 indices derived from
rain, 3 of air temperature, 2 of sunshine, 1 of sea temperature, 5 of waves, 3
of the tide at a fixed 09:00, and 2 for the time of year. A candidate missing
on more than 20% of tests is dropped; other gaps are filled with the median of
the tests the model is built from.

## Selection methods

Both of the published study's methods, with the code used before
(`forecast_lab/searcy_recipe.py`, unchanged): stepwise regression on the log
of the count, and a logistic regression whose inputs are added one at a time
while the cross-validated ranking score improves.

## Scoring

Each year from 2022 to 2026 is hidden in turn, both groups together. The whole
selection is redone from scratch on the other years, and the chosen model is
scored on the hidden year. The two-input model is refitted and scored the same
way on the same tests. Reported: ranking score for "fail" on all tests, on the
county's and on Surfrider's; for "far over"; Brier score; the forward-in-time
check; which inputs were chosen in each round and from all the data.

## Rule (from `adoption-rule.md`)

An automatically selected model is adopted only if its hidden-year ranking
score for "fail" is at least 0.01 above the two-input model's on all tests,
and no more than 0.01 below it on the county's tests or on Surfrider's tests.
Otherwise the two-input model stays.

## Results

Run on 11 December 2026, after this plan was written, by Claude Fable 5.2 with
the selection code unchanged.

**Tests.** 448, as expected (county 243, Surfrider 205). All 50 candidates
were kept; sea temperature and the wave measures are missing on 8 to 10% of
tests and were filled as planned. The saved inputs for Surfrider's test days
were built with an earlier download of the rain record and with different
limits for "fail" and "far over". The outcomes, the three-day rain and the
ground index of the two-input model were therefore taken from the 448-test
table used elsewhere (limits 104 and 312); the candidates' own rain measures
are as saved and differ slightly on 26 of Surfrider's test days.

| Model | All | County | Surfrider | Far over | Brier |
|---|---|---|---|---|---|
| Two inputs | 0.708 | 0.733 | 0.680 | 0.757 | 0.201 |
| Stepwise selection | 0.671 | 0.684 | 0.658 | 0.716 | 0.217 |
| Logistic selection | 0.646 | 0.683 | 0.604 | 0.701 | 0.220 |

Hidden-year ranking scores for "fail". Against the two-input model, stepwise
selection is 0.037 lower (90% range from re-drawing tests, -0.066 to -0.007)
and logistic selection 0.061 lower (-0.097 to -0.026).

Forward in time (2024 to 2026 from earlier years): two inputs 0.683, stepwise
0.689, logistic 0.683.

**Verdict.** Neither automatically selected model is adopted. Both score below
the two-input model on hidden years. The two-input model stays.

**What the selection chose.** Rounds out of five in which an input was chosen
(stepwise / logistic):

| Input | Rounds |
|---|---|
| Rain at the gauge on the previous day | 5 / 4 |
| Time of year (sine of the day of the year) | 4 / 5 |
| Falling tide at 09:00 | 3 / 3 |
| Rain over two days | 2 / 4 |
| Rain on the day | 2 / 1 |
| Indices derived from rain (four different ones) | 1 or 2 each / 0 or 1 |
| Sunshine on the previous day | 0 / 2 |
| Wave period | 0 / 2 |
| Sea temperature, tide height at 09:00, tidal range | 0 / 1 each |
| Air temperature, wave height, wave power, swell direction | never |

From all the data, stepwise chose gauge rain on the previous day, time of
year, rain on the day and a falling tide at 09:00; logistic chose time of
year, rain over two days, tide height at 09:00 and gauge rain on the previous
day.

## Follow-up, set before it was run

Three inputs are each added alone to the two-input model and judged by the
rule above: gauge rain on the previous day (log10, as in the search) and a
falling tide at 09:00, the two most-chosen inputs not already covered by
another test; and the average of the county's results posted 4 to 10 weeks
earlier (`lag_roll` in the saved inputs), which was not among the 50 because
it is a bacteria result.

Files: `docs/review/pooled_selection_scores.csv`,
`pooled_selection_inputs.csv`, `pooled_selection_tests.csv`.

**Follow-up results.** Hidden-year ranking score for "fail" on all 448 tests,
against 0.708 for the two-input model.

| Input added | Score | Difference | County | Surfrider | Weight (90% range) |
|---|---|---|---|---|---|
| Gauge rain on the previous day | 0.711 | +0.003 | +0.002 | +0.003 | 0.23 (0.00 to 0.48) |
| Falling tide at 09:00 | 0.710 | +0.002 | +0.009 | -0.008 | 0.46 (0.09 to 0.85) |
| County results 4 to 10 weeks old | 0.710 | +0.002 | +0.007 | -0.007 | 0.63 (-0.01 to 1.32) |

None is adopted. The first two are findings under the rule: their ranges
exclude zero and they do not lower the score.

## Wave size, added one at a time

Set down 11 December 2026, before it was run. The wave measures were among
the 50 candidates and were not chosen, but none was tested on its own. Two
are each added alone to the two-input model on the pooled tests, and judged
by the rule above: the average wave height over the 24 hours before the test
day (`wv_h24`) and the highest wave height in the 72 hours before
(`wv_hmax72`), both from the nearshore buoy as saved with the candidates.
Tests with no buoy value are left out, and the two-input model is scored on
the same tests. Also reported with no model: the share of tests failing, and
the two-input model's average hidden-year chance, in thirds of wave height.

**Wave results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by
a second model. The buoy value is missing for about 9% of tests.

| Input added | Tests | Two-input model | With the input | Difference | County | Surfrider | Weight per metre (90% range) |
|---|---|---|---|---|---|---|---|
| Average wave height, 24 hours before | 406 | 0.701 | 0.698 | -0.003 | -0.003 | -0.003 | -0.02 (-0.42 to 0.39) |
| Highest wave height, 72 hours before | 408 | 0.703 | 0.699 | -0.004 | -0.005 | -0.003 | 0.01 (-0.30 to 0.33) |

Neither is adopted and neither is a finding: both weights are close to zero.

Share failed, by thirds of average wave height over 24 hours (two-input
model's average chance in brackets): under 1.24 m, 66% (67%); 1.24 to 1.78 m,
56% (61%); over 1.78 m, 67% (64%). On the 26 tests with an average of 2.5 m or
more, 58% failed against 72% expected. Bigger surf comes with more rain
(correlation 0.47 with the rain term), which the model already uses.

File: `docs/review/wave_height_inputs.csv`.

## Swell that reaches Linda Mar

Set down 11 December 2026, before it was run. Offshore wave height ignores
direction, and swell from the south is largely blocked from Linda Mar (the
author's observation). One measure is added alone to the two-input model on
the pooled tests and judged by the rule above.

- **Measure.** From the hourly record of buoy 46237 (San Francisco Bar): the
  average, over the 24 hours ending at 08:00 Pacific on the test day, of the
  significant wave height in hours when the mean wave direction is between
  250 and 340 degrees (west-south-west round to north-north-west), with other
  hours counted as zero. Tests with fewer than 12 hours of buoy data in the
  window are left out.
- **Check on the build.** The same average with no direction filter should
  track the saved `wv_h24` closely; the correlation is reported.
- **Check on the cut-off, not further candidates.** The same measure with the
  southern limit at 230 and at 270 degrees.
- Also reported with no model: tests, share failed and the two-input model's
  average chance, for days when most hours were from outside the window, and
  for thirds of the measure otherwise.

The window is a first guess, not a measured property of the beach.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. The buoy file ends on 3 August 2026, so 41 tests have no value
(407 used). The unfiltered average reproduces the saved `wv_h24` (correlation
0.998). Over the whole buoy record, 28% of hours had a mean direction south of
250 degrees.

| Measure | Two-input model | With the measure | Difference | County | Surfrider | Weight per metre (90% range) |
|---|---|---|---|---|---|---|
| West swell, 250 to 340 degrees | 0.700 | 0.698 | -0.002 | -0.003 | -0.002 | -0.01 (-0.26 to 0.24) |
| Check: 230 to 340 degrees | 0.700 | 0.696 | -0.003 | -0.004 | -0.005 | -0.03 (-0.36 to 0.29) |
| Check: 270 to 340 degrees | 0.700 | 0.700 | +0.001 | -0.001 | -0.001 | -0.15 (-0.39 to 0.08) |

Not adopted, and not a finding: the weight is close to zero at every cut-off.

| Day's swell | Tests | Failed | Two-input model's average chance | Average offshore height (m) |
|---|---|---|---|---|
| Mostly from outside the window | 109 | 67% | 70% | 1.24 |
| In the window, smallest third | 100 | 67% | 63% | 1.14 |
| In the window, middle third | 99 | 56% | 58% | 1.66 |
| In the window, largest third | 99 | 62% | 64% | 2.35 |

On the 23 tests after a day of west swell averaging 2.5 m or more, 52% failed
against 71% expected.

Limits: the buoy is offshore of San Francisco, not at the beach; the window
is a guess; and the direction used is the one at the peak of the wave
spectrum, so a smaller swell from another direction on the same day is not
seen.

Files: `docs/review/west_swell_inputs.csv`, `west_swell_table.csv`.

## Buoy record extended

11 December 2026. NOAA's monthly files for the buoy were downloaded (August,
October and November 2026, and the last 45 days). The buoy reported nothing
from 3 August to 2 October 2026, so the earlier file was complete to that
date and the gap is the buoy's. Other gaps since 2022: 31 January to 18
February 2022, 25 August to 9 September 2022, 28 December 2023 to 9 January
2024, and 14 November to 19 December 2024. With the October data, 411 of the
448 tests have a value; the other 37 fall in those gaps.

The three wave measures, rebuilt from the hourly record on the 411 tests
(each over the hours ending at 08:00 Pacific on the test day):

| Measure | Two-input model | With the measure | Difference | County | Surfrider | Weight per metre (90% range) |
|---|---|---|---|---|---|---|
| Average height, 24 hours | 0.699 | 0.697 | -0.002 | -0.001 | -0.004 | -0.03 (-0.42 to 0.37) |
| Highest height, 72 hours | 0.699 | 0.694 | -0.005 | -0.006 | -0.006 | -0.01 (-0.32 to 0.31) |
| West swell only, 24 hours | 0.699 | 0.697 | -0.002 | -0.001 | -0.003 | -0.02 (-0.27 to 0.23) |

No verdict changes.

Since 20 November 2026 the buoy's 24-hour average has been 7 to 10 feet on
most days, in the top 5 to 15% of days since 2015, and 14.1 feet on 26
November. On 7 December it was 7.6 feet from the west (274 degrees), with no
rain in the three days before. Of the tests after the fitted record, those of
9, 13 and 16 November followed 24-hour averages of 10.1, 10.3 and 14.1 feet.

Files: `docs/review/wave_inputs_extended.csv`, `buoy_recent_days.csv`.

## Waves on the longer record, 2015 to 2021

Set down 11 December 2026, before it was run. The fitted record (2022 to
2026) has few large-surf days without rain. The buoy record begins in 2015,
and the winters of 2015-16 and 2018-19 were El Niño winters (the author's
suggestion). This is a check on a longer record, not a test of an input for
the model.

- **Tests.** The county's station 5 tests and Surfrider's creek-mouth tests
  from 1 January 2015 to 31 December 2021, with three-day rain and the ground
  index as saved in `forecast_lab/rule_frames.pkl`, and "fail" as a count
  above 104 for both groups.
- **Wave measures.** As rebuilt from the hourly buoy record: the average
  height over the 24 hours ending 08:00 Pacific on the test day; the highest
  height in the 72 hours; and the 24-hour average counting only swell from 250
  to 340 degrees.
- **Fits.** (a) The two-input equation fitted to 2015 to 2021 alone, with each
  year hidden in turn, with and without each wave measure. (b) All tests from
  2015 to 19 October 2026, with a yes-or-no term for 2022 onward in every
  model, with and without each wave measure. For each: the change in the
  hidden-year ranking score, and the wave weight with a 90% range (2,000
  re-draws within group, seed 20261211).
- **With no model.** For 2015 to 2021: tests, share failed and the two-input
  equation's average hidden-year chance by band of buoy height, for all tests
  and for dry days (under 1 mm in three days). The same for November to March
  of 2015-16 and 2018-19. Also the buoy's average height each winter, to see
  whether those two winters were larger.
- **How it is read.** A wave weight whose range excludes zero in (a) or (b),
  with the same sign in both, would be reported as a finding on the longer
  record. Otherwise it is reported as no effect found.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. 2015 to 2021: 553 tests (county 330, Surfrider 223), 508 with a
wave value. In those years 38% of the county's tests failed and 73% of
Surfrider's.

| Record | Measure | Tests | Change in score | Weight per metre (90% range) |
|---|---|---|---|---|
| 2015 to 2021 | Average height, 24 hours | 508 | -0.011 | 0.09 (-0.20 to 0.41) |
| 2015 to 2021 | Highest height, 72 hours | 508 | -0.001 | 0.08 (-0.14 to 0.31) |
| 2015 to 2021 | West swell only, 24 hours | 508 | -0.011 | 0.04 (-0.17 to 0.25) |
| 2015 to 2026, term from 2022 | Average height, 24 hours | 919 | -0.004 | 0.03 (-0.21 to 0.28) |
| 2015 to 2026, term from 2022 | Highest height, 72 hours | 919 | -0.002 | 0.04 (-0.14 to 0.22) |
| 2015 to 2026, term from 2022 | West swell only, 24 hours | 919 | -0.003 | 0.01 (-0.15 to 0.16) |

**Reading, by the rule set above.** No wave weight's range excludes zero on
either record. No effect found.

Not in the plan: because the two groups failed at such different rates before
2022, the average-height fit was repeated with a term for the group. 2015 to
2021: 0.04 (-0.28 to 0.37); county alone -0.07 (-0.49 to 0.34); Surfrider
alone 0.22 (-0.26 to 0.78). 2015 to 2026 with era and group terms: 0.02 (-0.21
to 0.27). Dry days only, 2015 to 2026: -0.10 (-0.41 to 0.23).

Dry days at a buoy average of 8 feet or more, 2015 to 2021: 19 tests, 53%
failed, against 45% of the 356 dry tests under 8 feet. Within each group the
two rates are the same: county 33% of 9 against 30%; Surfrider 70% of 10
against 69%. For 2022 to 2026: 6 tests, none failed, against 60% of 298.

The winters. The buoy's November-to-March average height was 8.2 feet in
2015-16, with 30 days at 10 feet or more, the largest winter in the record
before this one. 2018-19 averaged 6.7 feet, close to most other winters. This
winter to 11 December averages 8.5 feet. In the winter of 2015-16, 54% of 26
tests failed against 60% expected by the two-input equation fitted to 2015 to
2021; on its 10 dry days, 40% against 38%.

Files: `docs/review/waves_longer_record.csv`, `waves_2015_2021_bands.csv`.

## The measured groundwater stand-in as an input

Set down 11 December 2026, before it was run. The model's ground index is
built from rain. The project also holds a measured stand-in for groundwater:
the dry-weather flow of three neighbouring creeks (`docs/inferences.md`,
section 10). The question is whether it predicts the pooled tests as well as
the ground index, or adds to it.

- **Measure.** For each test, from `donor_flow_daily`: the lowest daily flow
  in the 7 days ending the day before the test, at each of Pescadero, San
  Gregorio and Pilarcitos, averaged in log space (log10). Tests with fewer
  than two gauges are left out.
- **Anomaly.** The same measure minus its average for that day of the year
  (a 31-day window centred on the date, over 2000 to 2021), so that it says
  whether the creeks are running above or below normal for the date.
- **Fits**, on the pooled tests, each year hidden in turn: (a) rain and the
  ground index (the base); (b) rain and the measure in place of the ground
  index; (c) rain, the ground index and the measure; (d) rain, the ground
  index and the anomaly. For (c) and (d) the new weight with a 90% range
  (2,000 re-draws within group, seed 20261211).
- **How it is read.** (c) and (d) are judged by the rule above. For (b), the
  measure would be a candidate to replace the ground index only if it scores
  at least 0.01 higher. The Coalition's water-table link predicts a positive
  weight in (d).

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. All 448 tests have the measure. It reproduces the project's
`baseflow_daily` table (correlation 1.00) and correlates 0.83 with the log of
the ground index.

| Model | All | County | Surfrider | Brier | Weights (90% range) |
|---|---|---|---|---|---|
| (a) Rain and ground index | 0.708 | 0.733 | 0.680 | 0.201 | ground -1.23 (-1.58 to -0.93) |
| (b) Rain and creek-flow measure | 0.696 | 0.708 | 0.682 | 0.206 | flow -1.17 (-1.55 to -0.85) |
| (c) Rain, ground index and creek-flow measure | 0.704 | 0.725 | 0.682 | 0.203 | ground -0.81 (-1.37 to -0.32); flow -0.50 (-1.08 to 0.07) |
| (d) Rain, ground index and flow above normal | 0.705 | 0.730 | 0.677 | 0.202 | anomaly -0.22 (-0.71 to 0.27) |

**Reading.** (b) scores 0.012 below the base, so the creek-flow measure does
not replace the ground index. (c) and (d) are not adopted and are not
findings. In (b) the weight is negative: lower creek flow, more failed tests,
the same direction as the ground index. In (d) the weight's range includes
zero and its sign is not the one the water-table link predicts.

With no model, on the 331 dry-day tests: 60% failed when the creeks were
above their 2000 to 2021 normal for the date (245 tests) and 60% when below
(86 tests).

Not in the plan, a check on figures in the paper's Section 5.2(d), which
were carried over from earlier work. County ocean tests on dry days (178):
against a long-run normal for the date, 56% to 59% failed when above and 49%
to 56% when below, depending on the years used for the normal; splitting the
178 tests at their middle value gives 61% to 64% against 48% to 52%, close to
the paper's 65% against 54%. Surfrider's creek-mouth tests on dry days (153):
61% to 65% when above against 65% to 69% when below under every definition
tried, which does not reproduce the paper's 64% against 52% "at the creek
mouth". The definition and the tests used for that figure have not been
traced.

File: `docs/review/groundwater_standin_inputs.csv`.

## What separates failures from passes on dry days

Written 12 December 2026, before the run. An exploration, not a test of an
input for the model: several measures are looked at together, so a single
range that excludes zero can arise by chance and is a lead, not a finding.

- **Tests.** The pooled tests with under 1 mm of rain on the day and the two
  days before (331), and the stricter set with under 1 mm in the seven days
  before as well.
- **Method.** A model with the ground index alone, fitted to these tests,
  each year hidden in turn. Then each measure added to it in turn: change in
  the ranking score on the same tests, and the measure's weight with a 90%
  range from 2,000 re-draws within group (seed 20261212).
- **Measures.** Days since rain and since a storm; rain over the past 7, 14
  and 30 days; the size of the last rain; the season's rain against normal;
  the two stores behind the ground index and the flow index; tide height at
  sampling; highest predicted high water in the day before; sea level above
  prediction; hour; weekend; the most recent result; which group sampled;
  time of year; and the year.
- **Reading.** With about twenty measures, one or two ranges excluding zero
  are expected by chance. Only a measure whose range excludes zero and which
  raises the score by 0.01 or more is reported as a lead worth a proper test.

**Results.** Run 12 December 2026 by Claude Fable 5.2, twice with two
different fitting routines, which agreed; not recomputed by a second model.
Full table: `docs/review/dry_days_exploration.csv`.

- **Tests.** 331 with under 1 mm in three days (60% failed); 236 of those
  with under 1 mm in the seven days before as well (65% failed).
- **The ground index alone.** Ranking score on hidden years 0.669 on the 331
  and 0.619 on the 236. By thirds of the ground index, driest to wettest,
  the county's dry-day tests failed 78%, 52% and 38% of the time and
  Surfrider's 77%, 69% and 48%.
- **On the 331 tests, nothing added to the ground index raised the score by
  0.01.** Changes ran from -0.013 to +0.003. One weight's range excluded
  zero: which group sampled (Surfrider 0.20 per standard deviation, 0.01 to
  0.41; 65% of Surfrider's dry-day tests failed against 56% of the
  county's), with the score 0.003 lower. Tide height at sampling: -0.18
  (-0.38 to 0.02), score +0.002.
- **On the 236 tests, one measure met the bar for a lead:** rain over the
  past 14 days, weight 0.35 (0.10 to 0.65), score +0.015. On days dry for a
  week, more rain in the week before that went with more failures than the
  ground index alone expected. Rain over the past 7 days also had a range
  excluding zero (0.25, 0.02 to 0.55; score +0.009), but in this set that
  measure is under 1 mm by construction.
- **Reading.** About 38 comparisons were made, so one or two ranges excluding
  zero are expected by chance. The 14-day rain result is a lead for a test
  set down in advance; nothing here is a finding.
