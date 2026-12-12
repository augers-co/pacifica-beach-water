# Test plan: one model for the county's and Surfrider's creek-mouth tests

Written 11 December 2026, before any of the results below were computed. This
is research toward the model that will be shared as version 0.1. "The current
model" below means the two-input model fitted to the county's 243 tests.

## Question

The county (station 5) and Surfrider (site "Linda Mar Beach/San Pedro Creek")
both test for enterococcus at the creek mouth, at points recorded within about
50 metres of each other, on different days. Can one model be built from both
sets of tests, and does it forecast each of them at least as well as a model
built from that set alone?

## Tests used

- **County:** the 243 tests in `open-data/rule_v0_1_worked.csv` (3 January 2022
  to 19 October 2026), with rain and ground index as frozen there.
- **Surfrider:** every enterococcus result at "Linda Mar Beach/San Pedro
  Creek" in table `bwtf_lindamar` from 1 January 2022 to 19 October 2026, the
  same period. One result per day (the highest). Rain over three days and the
  ground index are attached from the database exactly as
  `pipeline/forecast_rule.py` does for county tests (`_attach`). Results after
  19 October 2026 are kept back and not used.
- A test fails above 104 enterococcus per 100 mL, and is "far over" above 312,
  for both groups (decided by the author, 11 December 2026).

Reported before any model: the number of tests from each group by year and by
day of the week; the share failing and far over for each; and, for days on
which both sampled, the two results side by side.

## Models

All use the current equation's form, z = b0 + b1 ln(1 + R3) + b2 log10(max(G,
1)) + terms.

- **County only.** The current model.
- **Surfrider only.** The same two inputs, fitted to Surfrider's tests.
- **Pooled.** Fitted to both sets together, with one extra yes-or-no term for
  a Surfrider test, so that the two groups' results can sit at different
  levels.
- **Pooled, effects free to differ** (a check, not a candidate). The pooled
  model plus two more terms that let the effects of rain and of ground wetness
  differ for Surfrider's tests. If those two weights are distinguishable from
  zero, the two sets of tests do not respond alike and pooling is doubtful.

## Scoring

Version 0.1's published scores are first reproduced (0.726, 0.795, Brier
0.202). Then each year from 2022 to 2026 is hidden in turn, with that year's
tests from both groups hidden together; each model is refitted on the other
years and scored on the hidden one; results are pooled across years.

Each model is scored separately on the county's tests and on Surfrider's
tests: ranking score (area under the ROC curve) for "fail" and for "far over",
Brier score, and the forward-in-time check (2024, 2025, 2026 each from earlier
years only). Also reported: every weight with a 90% range from 2,000 random
re-draws of the tests (seed 20261211, re-drawn within each group), so that the
width of the ranges for rain and ground wetness can be compared between the
county-only and pooled models; and, for the pooled model, the share of tests
failing in each of the four levels (under 50%, 50 to 70%, 70 to 85%, 85% and
over) for each group, on hidden years.

## How the result is read (set now)

Pooling is supported if all three hold:

1. On the county's tests, the pooled model's hidden-year ranking score for
   "fail" is no more than 0.01 below the county-only model's.
2. On Surfrider's tests, it is no more than 0.01 below the Surfrider-only
   model's.
3. In the check model, the 90% ranges of both "effects differ" weights include
   zero.

If so, one model for both is the simpler description and rests on nearly twice
the tests. If not, the result is reported as it falls and the current model
stays. Whether the model changes is the author's decision.

## Results

Run on 11 December 2026, after this plan was written, by Claude Sonnet 5.5.
The pooled model's weights and its hidden-year scores for both groups were
recomputed independently by Claude Fable 5.2 and agree to four decimal places.
Version 0.1's published scores reproduced (0.726, 0.795, Brier 0.202).

**Tests.** County 243. Surfrider 205 test days from 6 January 2022 to 10
October 2026 (206 results; one day had two). Twelve Surfrider values carry a
"less than" or "greater than" mark and were used as recorded. Four Surfrider
results after 19 October were kept back. Pooled: 448.

| | County | Surfrider |
|---|---|---|
| Tests by year, 2022 to 2026 | 52, 50, 51, 49, 41 | 47, 47, 38, 39, 34 |
| Usual sampling days | Monday 205, Tuesday 33, Wednesday 5 | Thursday 88, Saturday 56, Friday 42, Sunday 13, other 6 |
| Failed (over 104) | 150 (62%) | 139 (68%) |
| Far over (over 312) | 61 (25%) | 62 (30%) |

Both groups sampled on the same day twice: 24 January 2022 (county 31,
Surfrider 30) and 25 November 2024 (2,146 and 2,851).

**Scores on hidden years** (ranking score for "fail" / "far over"; Brier):

| Model | On the county's tests | On Surfrider's tests |
|---|---|---|
| County only | 0.726 / 0.795; 0.202 | 0.689 / 0.728; 0.204 |
| Surfrider only | 0.738 / 0.791; 0.205 | 0.659 / 0.699; 0.204 |
| Pooled | 0.727 / 0.795; 0.202 | 0.669 / 0.716; 0.202 |

Forward in time (2024 to 2026 from earlier years), "fail": on the county's
tests, county only 0.712 and pooled 0.714; on Surfrider's tests, Surfrider
only 0.648 and pooled 0.653.

**Weights (90% range).**

| Model | Rain | Ground wetness | Surfrider term |
|---|---|---|---|
| County only | 0.77 (0.53 to 1.13) | -1.36 (-1.85 to -0.95) | |
| Surfrider only | 0.48 (0.26 to 0.74) | -1.09 (-1.64 to -0.62) | |
| Pooled | 0.62 (0.46 to 0.82) | -1.23 (-1.59 to -0.93) | 0.30 (-0.04 to 0.64) |

The pooled ranges are narrower than the county-only ones: 0.36 wide against
0.60 for rain, and 0.66 against 0.90 for ground wetness.

**Check, effects free to differ.** Surfrider's difference in the rain effect:
-0.29 (-0.71 to 0.07). In the ground-wetness effect: 0.27 (-0.45 to 0.94).
Both ranges include zero.

**Pooled model's levels on hidden years** (failed / tests):

| Level | County | Surfrider |
|---|---|---|
| Under 50% | 27 of 69 (39%) | 21 of 45 (47%) |
| 50 to 70% | 45 of 76 (59%) | 32 of 50 (64%) |
| 70 to 85% | 56 of 74 (76%) | 59 of 77 (77%) |
| 85% and over | 22 of 24 (92%) | 27 of 33 (82%) |

**Reading, by the rule set above.** All three conditions hold: on the county's
tests the pooled model scores 0.727 against 0.726; on Surfrider's tests 0.669
against 0.659; and neither "effects differ" range excludes zero. Pooling is
supported. It does not make the forecast of the county's test more accurate.
It rests the same two effects on 448 tests in place of 243 and narrows their
ranges. Every model ranks Surfrider's tests less well than the county's (0.66
to 0.69 against 0.73).

Not in the plan, noted by the agent: the model built only from Surfrider's
tests scores slightly higher on the county's tests (0.738) than the county's
own model, and the county's model scores higher on Surfrider's tests (0.689)
than Surfrider's own. With differences this small, that is consistent with the
two sets of tests responding alike.

Files: `docs/review/pooled_surfrider_scores.csv`, `pooled_surfrider_weights.csv`,
`pooled_surfrider_tests.csv`.
