# Test plan: the earlier tests, run again on the pooled creek-mouth tests

Written 11 December 2026, before any of the results below were computed. This
is research toward the model that will be shared as version 0.1.

## Why

The comparisons and the tests of extra inputs were all run on the county's 243
tests. The model now being considered is fitted to the county's and
Surfrider's creek-mouth tests together (448 tests). Each earlier result needs
checking on those tests before the paper can rest on it. Two inputs not tested
before are added: the hour of sampling and the day of the week.

## Tests used

The 448 tests in `docs/review/pooled_surfrider_tests.csv`: 243 from the county
(station 5) and 205 from Surfrider ("Linda Mar Beach/San Pedro Creek"), 3
January 2022 to 19 October 2026, with rain over three days (R3) and the ground
index (G) as attached there. A test fails above 104 enterococcus per 100 mL
and is "far over" above 312.

## The base model

z = b0 + b1 ln(1 + R3) + b2 log10(max(G, 1)), fitted to all 448 tests with no
term for the group. First reproduce its figures from the earlier run: weights
2.055, 0.617 and -1.227; hidden-year ranking score for "fail" 0.708 on all
tests, 0.733 on the county's and 0.680 on Surfrider's; 0.757 for "far over";
Brier 0.2013. Stop if they do not reproduce.

## Scoring, for everything below

Each year from 2022 to 2026 is hidden in turn, with both groups' tests from
that year hidden together. The model is refitted on the other years and gives
a chance for each hidden test. Results are pooled across years. Reported:
ranking score (area under the ROC curve) for "fail" on all tests, on the
county's and on Surfrider's; ranking score for "far over"; Brier score; the
forward-in-time check (2024, 2025 and 2026 each from earlier years only); and
each new weight with a 90% range from 2,000 random re-draws of the tests (seed
20261211, re-drawn within each group). Fitting and scoring use the functions
in `pipeline/forecast_rule.py`.

A candidate that needs an input some tests lack is scored only on the tests
that have it, and the base model is refitted and scored on exactly those
tests.

## Sampling times

County: `CollectionTime` in `ceden_raw`, as in the tide-state test. Surfrider:
"collection time (America/Los_Angeles)" in `bwtf_lindamar`; where a day has
two results, the time of the higher one. A time is usable if it falls from
05:00 to 20:00 local time. Tests with no usable time are left out of the tide
and sampling-hour candidates, and counted in the results.

## Part 1. Comparisons (described, with no rule)

**1a. The forecast against what a surfer otherwise has.** On all 448 tests and
for each group: of the tests that failed, the share each of these warned
about; of the tests that passed, the share each wrongly warned about; and each
one's ranking score.

- the base model's hidden-year chance at 50% or more, and at 70% or more
- the "72 hours after rain" rule: 2.5 mm (0.1 inch) or more in the three days,
  and 12.7 mm (0.5 inch) or more
- the last result: the most recent creek-mouth result from either group
  sampled 2 to 14 days before, warning if it failed (scored on tests that have
  one; its ranking score uses the count itself)
- always warn

Also the matched comparison used before: at the same share of wrong warnings
as the last result (and as the 2.5 mm rule), the share of failures the
forecast catches.

**1b. Ground wetness against the calendar.** Six models, as before: rain and
ground index (the base); rain and a smooth calendar season (sine and cosine of
the day of the year); rain and a yes-or-no term for November to April; rain
alone; ground index alone; rain, ground index and the smooth season together.

## Part 2. Candidates (with a rule)

Each is added to the base model.

**2a. Tide state at sampling.** Tide times are NOAA's predicted high and low
waters at Half Moon Bay (9414131) with no offset, as the author chose. States
are defined as in `docs/test-plans/v0.2-tide-state.md`.

- A: three yes-or-no terms for Low, Mid-incoming and Mid-outgoing (High is the
  reference).
- B: the predicted height at the sampling time (m) and a yes-or-no term for a
  falling tide.

Also reported with no model: tests, share failed and share far over in each
state, for all tests and for each group.

**2b. Sea level.** As defined in `docs/test-plans/v0.2-tide-sea-level.md`,
each as one term: T1, the highest predicted high water in the 24 hours before
sampling; T2, sea level above prediction averaged over those 24 hours; T3, the
highest observed water in the 48 hours before. Sampling time as recorded where
usable, otherwise 09:00. T4 of that test is covered by 2a.

**2c. Hour of sampling and day of the week** (new).

- H: the hour of sampling as a number (09:30 is 9.5), one term.
- W: a yes-or-no term for Saturday or Sunday.
- HW: both.

The county samples mostly on Monday mornings and Surfrider mostly from
Thursday to Saturday, so either input could stand in for the group. To see
whether it does, each is also fitted with a yes-or-no term for a Surfrider
test added to both the base and the candidate. And to see whether either
helps Surfrider's tests in particular, the base and each candidate are also
fitted to and scored on Surfrider's 205 tests alone.

Also reported with no model: tests and share failed by day of the week and by
hour of sampling (before 9, 9 to 11, 11 to 13, after 13), for each group.

**2d. The most recent result.** One term: log10 of the most recent creek-mouth
result from either group that was public on the test morning. As in
`docs/test-plans/v0.2-recent-results.md`: a Surfrider result counts if its
publication time is before 00:00 Pacific on the test day and it was sampled no
more than 14 days before; a county result counts if sampled 2 to 14 days
before. The more recently sampled of the two is used.

## Rule for adopting a candidate (set now)

A candidate qualifies only if both hold, on the same tests:

1. Its hidden-year ranking score for "fail" on all tests is above the base
   model's by at least 0.01 if it adds one term, or 0.02 if it adds more.
2. It is no more than 0.01 below the base model on the county's tests and on
   Surfrider's tests taken separately.

The fits in 2c with a Surfrider term, and on Surfrider's tests alone, are
checks and are not candidates. If nothing qualifies, the base model stays and
the results are reported as null results. Whether the model changes is the
author's decision.

## If a step can be read two ways

Report both readings and say which was used. Do not choose silently.

## Results

Run on 11 December 2026, after this plan was written, by Claude Sonnet 5.5.
Claude Fable 5.2 recomputed the base model, Part 1b and Part 2c from the
database with separate code, and the scores and weights of 2a, 2b and 2d from
the per-test table; all agree to four decimal places. The tide states for the
county's 243 tests match the earlier tide-state run, and the predicted heights
for Surfrider's tests were recomputed from NOAA's highs and lows and agree.

**Base model.** Reproduced: weights 2.055, 0.617, -1.227; hidden-year ranking
score for "fail" 0.708 on all tests, 0.733 on the county's, 0.680 on
Surfrider's; 0.757 for "far over"; Brier 0.2013. Forward in time: 0.683 for
"fail", 0.750 for "far over".

**Tests with a usable time.** County 243 of 243; Surfrider 195 of 205. Ten
Surfrider tests carry times outside 05:00 to 20:00 (between 21:50 and 04:55)
and are left out of 2a and of the hour candidates. Twelve more Surfrider times
fall between 05:00 and 06:00 and were kept, as the plan says; some of these
may also be entry errors.

### Part 1a. The forecast against what a surfer otherwise has (448 tests)

| Warning | Failures warned about | Passes wrongly warned about | Ranking score |
|---|---|---|---|
| Forecast, chance 50% or more | 83% | 57% | 0.708 |
| Forecast, chance 70% or more | 58% | 26% | 0.708 |
| Rain rule, 2.5 mm in three days | 28% | 12% | 0.579 |
| Rain rule, 12.7 mm in three days | 15% | 4% | 0.556 |
| Last result failed (447 tests) | 68% | 60% | 0.544 |
| Always warn | 100% | 100% | 0.5 |

The forecast's ranking score is that of its chance; the rain rules' are those
of the yes-or-no warning; the last result's is that of its count.

Matched comparison: at the last result's share of wrong warnings, the forecast
catches 86% of failures against the last result's 68% (county tests 89%
against 69%; Surfrider tests 83% against 66%). At the 2.5 mm rule's share of
wrong warnings it catches 32% against 28%.

Read two ways: "the last result" was taken as written (sampled 2 to 14 days
before, either group). Requiring it to have been public that morning, as in
2d, changes it on 124 tests and gives 67% warned, 56% wrongly warned (445
tests); the forecast then catches 82% at the same share of wrong warnings.

### Part 1b. Ground wetness against the calendar

| Model | All | County | Surfrider | Far over | Brier |
|---|---|---|---|---|---|
| Rain and ground index (base) | 0.708 | 0.733 | 0.680 | 0.757 | 0.201 |
| Rain and smooth calendar season | 0.687 | 0.713 | 0.655 | 0.738 | 0.208 |
| Rain and November to April | 0.645 | 0.662 | 0.628 | 0.673 | 0.212 |
| Rain alone | 0.556 | 0.593 | 0.517 | 0.649 | 0.223 |
| Ground index alone | 0.635 | 0.636 | 0.634 | 0.609 | 0.217 |
| Rain, ground index and season | 0.693 | 0.722 | 0.662 | 0.744 | 0.206 |

### Part 2. Candidates

Hidden-year ranking score for "fail", base and candidate on the same tests.

| Candidate | Tests | Base | Candidate | Difference | County | Surfrider | Needed |
|---|---|---|---|---|---|---|---|
| 2a A, four tide states | 438 | 0.709 | 0.703 | -0.006 | -0.012 | -0.005 | +0.02 |
| 2a B, tide height and direction | 438 | 0.709 | 0.714 | +0.005 | -0.003 | +0.012 | +0.02 |
| 2b T1, highest predicted high water | 448 | 0.708 | 0.711 | +0.003 | -0.003 | +0.003 | +0.01 |
| 2b T2, sea level above prediction | 397 | 0.724 | 0.723 | -0.001 | 0.000 | -0.006 | +0.01 |
| 2b T3, highest observed water | 398 | 0.724 | 0.719 | -0.006 | -0.007 | -0.008 | +0.01 |
| 2c H, hour of sampling | 438 | 0.709 | 0.705 | -0.004 | 0.000 | -0.007 | +0.01 |
| 2c W, weekend | 448 | 0.708 | 0.704 | -0.004 | -0.002 | -0.008 | +0.01 |
| 2c HW, both | 438 | 0.709 | 0.701 | -0.007 | -0.001 | -0.016 | +0.02 |
| 2d, most recent public result | 445 | 0.710 | 0.704 | -0.006 | -0.001 | -0.011 | +0.01 |

"County" and "Surfrider" are the differences on each group's tests. T2 and T3
lack 51 tests, all in 2024, where San Francisco's observed record has a gap.

**Verdict.** No candidate qualifies. None reaches the gain the rule needs; the
largest is +0.005 for 2a B, against +0.02. The base model stays.

**New weights (90% range).**

- 2a A, against High: Low 0.62 (0.12 to 1.14); Mid-incoming 0.09 (-0.38 to
  0.59); Mid-outgoing 0.45 (-0.02 to 0.99).
- 2a B: height -0.46 per metre (-0.80 to -0.14); falling 0.17 (-0.18 to 0.56).
- 2b: T1 -1.22 per metre (-2.10 to -0.36); T2 1.40 (-1.09 to 4.22); T3 -0.70
  (-1.62 to 0.25).
- 2c: hour 0.02 per hour (-0.06 to 0.10); weekend 0.16 (-0.32 to 0.66).
- 2d: 0.12 (-0.15 to 0.42).

Three ranges exclude zero: tests near low water failed more often than the
base model expected, and tests at a higher predicted tide, or after a higher
predicted high water, failed less often. On the county's 243 tests alone the
same weights pointed the same way with ranges that included zero. With 448
tests the lean toward low water is clearer, but it does not rank hidden tests
better by the margin set, so it is not adopted.

What happened in each tide state, with no model:

| State | Tests | Failed | Far over | County: tests, failed | Surfrider: tests, failed |
|---|---|---|---|---|---|
| Low | 101 | 68% | 30% | 50, 68% | 51, 69% |
| Mid-incoming | 130 | 62% | 25% | 72, 58% | 58, 66% |
| High | 117 | 61% | 26% | 75, 57% | 42, 67% |
| Mid-outgoing | 90 | 68% | 32% | 46, 67% | 44, 68% |

**2c checks.** With a term for a Surfrider test in both models: hour 0.702 to
0.697, weekend 0.705 to 0.703. Fitted to Surfrider's tests alone: hour 0.649
to 0.640 (195 tests), weekend 0.659 to 0.652 (205), both 0.649 to 0.631. Every
weight's range includes zero. The county has no tests from Thursday to Sunday
and Surfrider has two on Monday or Tuesday, so the day of the week cannot be
separated from the group in these data.

Share failed by hour of sampling: county before 9, 56% of 39; 9 to 11, 63% of
178; 11 to 13, 58% of 24. Surfrider before 9, 74% of 62; 9 to 11, 57% of 49;
11 to 13, 64% of 36; after 13, 71% of 48.

**2d.** 445 tests had a public recent result. For 200 of Surfrider's 204 it
was the county's; for 66 of the county's 241 it was Surfrider's.

Noted by the agent: the column of hidden-year chances saved in
`pooled_surfrider_tests.csv` is from the model with a Surfrider term, so it
differs from the base model's chances used here.

Files: `docs/review/pooled_reruns_comparisons.csv`, `pooled_reruns_calendar.csv`,
`pooled_reruns_candidates.csv`, `pooled_reruns_weights.csv`,
`pooled_reruns_descriptive.csv`, `pooled_reruns_tests.csv`.

## Follow-up: does the tide-height effect hold up?

Set down 11 December 2026, before these checks were run. The question here is
whether the height of the tide at sampling affects results, not whether it
improves the forecast. All fits add the predicted tide height at the recorded
sampling time (metres) to the two-input model, on the 438 tests with a usable
time.

1. **Each group.** The height weight fitted to the county's tests alone and to
   Surfrider's alone, each with a 90% range (2,000 re-draws, seed 20261211),
   and the difference between the groups from one fit with a term for it.
2. **Each year.** The height weight fitted to each year's tests alone.
3. **Dry days and rain days.** The weight on tests with under 1 mm of rain in
   three days, and on the rest.
4. **Steadiness.** Tests divided into quarters by tide height: share failed,
   and the two-input model's average hidden-year chance, for all tests and
   for each group.
5. **Doubtful times.** The pooled weight with Surfrider's 12 tests timed
   between 05:00 and 06:00 also left out.

The effect is said to hold up if the weight is negative in both groups, in at
least four of the five years, and on both dry and rain days, and the range of
the difference between groups includes zero. Otherwise the result is reported
as it falls.

### Results of the follow-up

Run 11 December 2026 by Claude Fable 5.2; not recomputed by a second model.

| Tests | Number | Height weight per metre (90% range) |
|---|---|---|
| All with a usable time | 438 | -0.45 (-0.78 to -0.13) |
| County only | 243 | -0.13 (-0.58 to +0.32) |
| Surfrider only | 195 | -0.78 (-1.37 to -0.25) |
| Difference, Surfrider minus county | 438 | -0.71 (-1.42 to -0.04) |
| 2022 | 99 | -0.35 (-1.11 to +0.49) |
| 2023 | 93 | -0.27 (-1.16 to +0.41) |
| 2024 | 88 | -1.05 (-2.33 to -0.10) |
| 2025 | 87 | -0.88 (-1.82 to -0.18) |
| 2026 | 71 | -0.06 (-0.97 to +0.90) |
| Dry days | 321 | -0.35 (-0.72 to +0.01) |
| Rain days | 117 | -0.84 (-1.83 to -0.07) |
| Leaving out Surfrider tests timed 05:00 to 06:00 (10) | 428 | -0.47 (-0.82 to -0.14) |

By quarter of tide height (share failed / the two-input model's average
chance):

| Tide height (m) | All | County | Surfrider |
|---|---|---|---|
| Under 0.52 | 62% / 58% (110) | 55% / 59% (56) | 69% / 57% (54) |
| 0.52 to 0.98 | 67% / 66% (109) | 65% / 66% (55) | 69% / 65% (54) |
| 0.98 to 1.27 | 69% / 70% (109) | 65% / 71% (65) | 75% / 69% (44) |
| Over 1.27 | 59% / 66% (110) | 61% / 63% (67) | 56% / 72% (43) |

**Reading, by the rule set above.** The weight is negative in both groups, in
all five years, and on dry and rain days. The fourth condition fails: the
range of the difference between the groups excludes zero. So the effect does
not hold up as one effect common to both groups. It is clear in Surfrider's
tests and cannot be told from zero in the county's. It is also not steady
across the range: the difference from what the model expects shows mainly in
the lowest and highest quarters of Surfrider's tests.

The county samples within a narrow band of hours (half its tests between
09:20 and 10:30); Surfrider's recorded times run from 05:10 to 18:00, and some
are doubtful.

Files: `docs/review/tide_height_checks.csv`, `tide_height_by_quarter.csv`.

**Direction.** Not in the follow-up plan; run afterwards. Height and a
yes-or-no term for a falling tide at sampling, fitted together:

| Tests | Height per metre | Falling |
|---|---|---|
| All (438) | -0.45 (-0.80 to -0.14) | +0.17 (-0.18 to +0.56) |
| County (243) | -0.16 (-0.62 to +0.28) | +0.27 (-0.24 to +0.79) |
| Surfrider (195) | -0.78 (-1.37 to -0.26) | -0.04 (-0.59 to +0.53) |

Share failed on a rising and a falling tide: county 60% of 139 and 64% of 104;
Surfrider 68% of 98 and 66% of 97. Direction shows no effect distinguishable
from zero in either group.

## The matched comparison on one set of tests

11 December 2026, Claude Fable 5.2; not recomputed by a second model. The
paper's Table 4 uses the 447 tests that have a creek-mouth test 2 to 14 days
before. The matched figure for the rain rule in Part 1a above (the forecast
catching 31.8% at the rain rule's share of false alarms) was computed on all
448. Recomputed on the 447 so that every figure in Table 4 and the text
beside it rests on the same tests:

| Rule | Failures caught | False alarms | Forecast cut-off giving the same false alarms | Forecast: failures caught |
|---|---|---|---|---|
| Most recent result failed | 67.7% | 60.4% (96 of 159) | chance of 47.1% or more | 85.8% |
| Rain, 2.5 mm or more in three days | 27.4% | 11.9% (19 of 159) | chance of 79.0% or more | 30.9% |

The paper's 32% for the rain-rule comparison becomes 31%. The cut-offs are
on the hidden-year chances in `docs/review/pooled_reruns_tests.csv`.
