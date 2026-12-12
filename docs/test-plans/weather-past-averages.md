# Past weather as an input: temperature and sunshine averaged over earlier days

Written 12 December 2026, before the run.

## Question

Do measures of past weather, such as the average air temperature over the
previous days or weeks, improve the forecast, in the dry season above all?
The automatic selection included three measures of air temperature and two
of sunshine and never or rarely picked them. This looks at longer averages
and at the dry season by itself.

## Data

Daily mean and maximum air temperature and daily solar energy from the
project's `wx_extra_daily` table (2000 to 7 December 2026), with the 448
pooled tests in `docs/review/pooled_reruns_tests.csv`.

## Measures (14)

Each averaged over the 3, 7, 14 and 30 days ending the day before the test,
so that it can be known in advance:

- mean air temperature (4);
- maximum air temperature (4);
- solar energy (4).

And, to tell warmth apart from the time of year: the 7-day and 30-day mean
temperature minus what is normal for that date, with normal taken from a
smooth yearly curve fitted to 2000 to 2021 (2).

## Method

Each measure added to the two-input model, every year hidden in turn: change
in the ranking score on all 448 tests and on each group, and the weight with
a 90% range (2,000 re-draws within group, seed 20261212).

Then two secondary readings on parts of the record, scored the same way with
the model fitted to those tests alone: the dry season (May to October, 240
tests) and dry days (under 1 mm in three days, 331 tests).

## Reading

By `adoption-rule.md`, on all 448 tests: adopted at a gain of 0.01 or more
with neither group more than 0.01 lower; a finding if the weight's range
excludes zero and the score is not lowered. With 14 measures and three sets
of tests there are 42 comparisons, so two or more ranges excluding zero are
expected by chance. A result on the dry season or dry days alone is a lead,
not a finding. Temperature and the ground index both follow the seasons, so
a weight on raw temperature may only repeat the season; the two measures
against normal are the check on that.

## Results

Run 12 December 2026 by Claude Fable 5.2; not recomputed by a second model.
Full table: `docs/review/weather_past_averages.csv`.

| Measure, added to the model | All 448: change in score | Dry season (240) | Dry days (331) |
|---|---|---|---|
| Mean temperature, past 3, 7, 14, 30 days | -0.010, -0.011, -0.009, -0.007 | -0.019, -0.006, -0.004, -0.000 | -0.015, -0.013, -0.012, -0.007 |
| Maximum temperature, past 3, 7, 14, 30 days | -0.018, -0.018, -0.016, -0.012 | -0.022, -0.009, -0.012, -0.005 | -0.017, -0.022, -0.018, -0.011 |
| Solar energy, past 3, 7, 14, 30 days | -0.006, -0.004, -0.004, -0.004 | -0.007, -0.009, -0.007, -0.009 | -0.006, -0.003, -0.004, -0.005 |
| Temperature against normal, past 7 and 30 days | -0.020, -0.014 | -0.018, -0.012 | -0.030, -0.026 |

In all 42 comparisons the score was lower with the measure than without, and
every weight's 90% range included zero (the largest weight was 0.14 per
standard deviation). The weight on the ground index kept a range excluding
zero in every one.

Past temperature and the ground index carry much of the same information:
across the 448 tests, mean temperature over the past 30 days and the log of
the ground index have a correlation of -0.86.

## Reading, by the rule

Null for all 14 measures, on all tests, in the dry season and on dry days.

## A further look, not in the plan

Run after the results above, to see what past weather does when the ground
index is taken out. With rain and one weather measure, and no ground index,
every year hidden in turn (`docs/review/weather_in_place_of_ground.csv`):

| In place of the ground index | Past 7 days | 14 | 30 | 60 | 90 |
|---|---|---|---|---|---|
| Mean temperature | 0.659 | 0.665 | 0.680 | 0.687 | 0.673 |
| Maximum temperature | 0.653 | 0.657 | 0.679 | 0.688 | 0.678 |
| Solar energy | 0.587 | 0.600 | 0.623 | 0.655 | 0.682 |

Against 0.708 with the ground index. Warmer past weeks go with more
failures, and a long average of temperature does nearly as well as the
ground index, but not as well, and adds nothing to it. Temperature against
what is normal for the date adds nothing either, so on this record the
pattern follows the season and cannot be pinned on warmth itself.

## Counts and temperature, in the ocean and in the creek

Written 12 December 2026, before the run. The author, looking at the summer
of 2024 on the site's record page, sees counts rising and falling with
temperature. The tests above scored pass or fail at the ocean sampling place
only. This looks at the counts themselves, and at the creek, where an
earlier note in this project suggested warmth may matter.

- **Data.** (a) The 448 pooled ocean tests, by count. (b) The Coalition's
  enterococcus counts at its four creek places (from July 2024) and its
  E. coli counts (from January 2025), copy on Surfrider's website, highest
  per day, 30 March 2026 left out.
- **Method.** Ordinary regression of log10 of the count on ln(1 + rain over
  three days), log10 of the ground index, and one temperature measure, with
  a 90% range from 2,000 re-draws of the mornings (seed 20261212). Three
  temperature measures, all ending the day before: mean temperature over 7
  days; that minus normal for the date; and that minus the mean of the 30
  days before it (a warm or cool spell against the recent weeks). All
  mornings, then dry mornings alone (under 1 mm in three days).
- **Also.** For May to October 2024 alone, the simple correlation of the
  count with the 7-day temperature and with the ground index, to show how
  far one summer can tell the two apart.
- **Reading.** Exploratory. Six sets of counts, three measures and two sets
  of mornings give 36 weights, so two or three ranges excluding zero are
  expected by chance. A temperature effect is a lead only if it shows in the
  measures against normal or against recent weeks, not only in raw
  temperature, which repeats the season.

**Results.** Run 12 December 2026 by Claude Fable 5.2; not recomputed by a
second model. Full table: `docs/review/counts_and_temperature.csv`. Weights
are the change in log10 of the count per degree C, with rain and the ground
index in the regression; in brackets, the same as a multiple of the count
per 3 degrees.

*Ocean sampling place (448 tests; 331 dry).* No weight's range excludes
zero. Temperature against normal: 0.005 (-0.027 to 0.036) on all tests,
-0.009 (-0.043 to 0.023) on dry ones.

*Creek, temperature over 7 days against normal for the date.*

| Place | Enterococcus, all mornings | Enterococcus, dry | E. coli, all mornings | E. coli, dry |
|---|---|---|---|---|
| Linda Mar Bridge | 0.013 (-0.036 to 0.071) | -0.005 (-0.056 to 0.053) | -0.013 (-0.086 to 0.067) | -0.027 (-0.112 to 0.064) |
| Sanchez Adobe | 0.045 (0.005 to 0.089) [1.4] | 0.034 (-0.007 to 0.078) | 0.061 (-0.006 to 0.125) | 0.069 (0.002 to 0.132) [1.6] |
| Peralta Bridge | 0.049 (0.009 to 0.093) [1.4] | 0.035 (-0.003 to 0.078) | 0.062 (0.009 to 0.120) [1.5] | 0.057 (0.003 to 0.108) [1.5] |
| Creek mouth | 0.038 (-0.005 to 0.088) | 0.033 (-0.010 to 0.088) | 0.039 (-0.020 to 0.112) | 0.011 (-0.051 to 0.090) |

*Creek, temperature against the 30 days before.* No positive weight's range
excludes zero. Two negative ones do, both at Linda Mar Bridge on dry
mornings (enterococcus -0.044, -0.087 to -0.002; E. coli -0.084, -0.149 to
-0.010).

*May to October 2024 alone (rank correlations).* Ocean, 47 tests: count with
temperature 0.28, count with the ground index -0.41, temperature with the
ground index -0.69. Creek, 16 or 17 mornings from July: count with
temperature 0.41 at Linda Mar Bridge, 0.47 at Sanchez Adobe, 0.53 at Peralta
Bridge, -0.09 at the creek mouth; count with the ground index -0.17, -0.41,
-0.72 and -0.78.

**Reading.** At the ocean sampling place, counts show no link with
temperature once rain and the ground index are accounted for. In the creek,
at Sanchez Adobe and Peralta Bridge, counts were higher in weeks warmer than
normal for the date, by roughly 1.4 to 1.6 times per 3 degrees, in both
indicators. Five of the sixteen creek ranges for that measure exclude zero,
all at those two places and all positive, where one or two would be expected
by chance; the two indicators are measured on the same water and are not
independent. The measure against the previous 30 days shows no such effect.
By the reading set above this is a lead for the creek, not a finding, and it
is not a forecast input, because the model forecasts the ocean test.
