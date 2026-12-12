# Test plan: adding the Coalition's creek-mouth site as a third group

Written 11 December 2026, before any of the results below were computed. This
is research toward the model that will be shared as version 0.1. It follows
`pooled-surfrider.md`, which supported one model for the county's and
Surfrider's creek-mouth tests ("the two-group model").

## Question

The Linda Mar Water Quality Coalition samples a site it calls the creek mouth,
recorded about 25 metres from Surfrider's site. Can its tests be added to the
two-group model as a third group, without the model forecasting any group's
tests worse, and do rain and ground wetness act on them as they do on the
others?

## Tests used

- **County:** the 243 tests in `open-data/rule_v0_1_worked.csv`, with rain and
  ground index as frozen there.
- **Surfrider:** as in `pooled-surfrider.md` (site "Linda Mar Beach/San Pedro
  Creek", 1 January 2022 to 19 October 2026, one result per day, the highest).
- **Coalition creek mouth:** every enterococcus result at "Creek Mouth - LM
  Water Quality Coalition" in table `bwtf_lindamar` from 8 July 2024 to 19
  October 2026, one result per day (the highest). Rain and ground index are
  attached from the database as for Surfrider's tests.
- A test fails above 104 and is "far over" above 312, for all three groups.
- The Coalition's three upstream sites are not included.

Reported first: tests from each group by year and by day of the week; the
share failing and far over for each; and how many Coalition tests fall on the
same day as a county test.

## Models

All use the form z = b0 + b1 ln(1 + R3) + b2 log10(max(G, 1)) + terms.

- **County only**, **Surfrider only**, **Coalition only**: the two inputs,
  fitted to one group.
- **Two-group:** county and Surfrider together, with a yes-or-no term for a
  Surfrider test.
- **Three-group:** all three together, with a yes-or-no term for a Surfrider
  test and another for a Coalition test.
- **Three-group, Coalition's effects free to differ** (a check, not a
  candidate): the three-group model plus two terms that let the effects of
  rain and of ground wetness differ for the Coalition's tests.

## Scoring

Each year from 2022 to 2026 is hidden in turn, with that year's tests from all
groups hidden together; each model is refitted on the other years and scored
on the hidden one; results are pooled across years. The Coalition's tests
exist only in 2024, 2025 and 2026, so the Coalition-only model is scored on
those three years, each from the other two.

Each model is scored separately on each group's tests: ranking score (area
under the ROC curve) for "fail" and for "far over", and Brier score. Also
reported: every weight with a 90% range from 2,000 random re-draws (seed
20261211, re-drawn within each group); the widths of the ranges for rain and
ground wetness in the two-group and three-group models; and, for the
three-group model, the share of tests failing in each of the four levels for
each group, on hidden years.

Because the Coalition and the county usually sample on the same mornings,
those pairs share the same rain and ground wetness. The 90% ranges are
therefore also computed with whole days re-drawn in place of single tests, and
both versions are reported.

## How the result is read (set now)

Adding the Coalition's creek-mouth site is supported if all four hold:

1. On the county's tests, the three-group model's hidden-year ranking score
   for "fail" is no more than 0.01 below the two-group model's.
2. On Surfrider's tests, the same.
3. On the Coalition's tests, the three-group model is no more than 0.01 below
   the Coalition-only model.
4. In the check model, the 90% ranges of both "effects differ" weights include
   zero, under both ways of re-drawing.

If not, the result is reported as it falls and the two-group model stands.
Whether the model changes is the author's decision.

## Results

Run on 11 December 2026, after this plan was written, by Claude Sonnet 5.5.
The group counts, the failure shares and the check model's weights were
recomputed independently by Claude Fable 5.2 and agree. The two-group
figures from `pooled-surfrider.md` reproduced.

**Tests.** County 243, Surfrider 205, Coalition creek mouth 118 (8 July 2024
to 19 October 2026; by year 25, 51 and 42; 117 on a Monday). Ninety-seven of
the Coalition's tests fall on the same day as a county test.

| | County | Surfrider | Coalition creek mouth |
|---|---|---|---|
| Failed (over 104) | 150 of 243 (62%) | 139 of 205 (68%) | 107 of 118 (91%) |
| Far over (over 312) | 61 (25%) | 62 (30%) | 62 (53%) |

**Hidden-year ranking score for "fail".**

| Model | On the county's tests | On Surfrider's tests | On the Coalition's tests |
|---|---|---|---|
| Two-group | 0.727 | 0.669 | 0.831 |
| Three-group | 0.727 | 0.672 | 0.781 |
| Coalition only | | | 0.763 |

**The four conditions.**

1. Holds: on the county's tests the three-group model scores 0.7274 against
   the two-group model's 0.7271.
2. Holds: on Surfrider's tests, 0.672 against 0.669.
3. Holds: on the Coalition's tests, 0.781 against 0.763 for the Coalition-only
   model.
4. **Fails.** The Coalition's difference in the rain effect is 0.26 (-0.34 to
   1.13 re-drawing tests; -0.31 to 1.17 re-drawing days), which includes zero.
   Its difference in the ground-wetness effect is -1.66 (-8.88 to -0.33
   re-drawing tests; -8.66 to -0.39 re-drawing days), which excludes zero both
   ways.

**Reading, by the rule set above.** Adding the Coalition's creek-mouth site is
not supported. The two-group model stands.

Ground wetness acts more strongly on the Coalition's results than on the
other two groups'. In the Coalition's tests, 98% failed on the driest third of
ground, 97% on the middle third and 77% on the wettest. For the county's and
Surfrider's tests over the same period, with the same cut points, the shares
were 79%, 69% and 46%. The Coalition's site also sits at a different level:
nine tests in ten fail there, and the three-group model never puts one of its
tests below 70%.

Cautions. With so few passing tests (11), the Coalition-only fit is unstable:
about 13% of the re-draws gave no usable fit and were left out, which may bias
the ranges in condition 4. The lower ends of those ranges are not meaningful.
The direction and the plain shares above do not depend on the re-draws.

Files: `docs/review/three_group_scores.csv`, `three_group_weights.csv`,
`three_group_tests.csv`.
