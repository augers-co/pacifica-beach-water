# Would two models do better than one?

Written 12 December 2026, before the run.

## Question

The model is one equation for the whole year. Would the forecast be better
with two: one for the rainy season and one for the dry season, or one for
rainy days and one for dry days?

## Tests

The 448 pooled tests in `docs/review/pooled_reruns_tests.csv`.

## What is compared

Each with every year hidden in turn, scored on the same 448 tests, and for
the county's and Surfrider's tests separately.

1. **One model** (as now): rain over three days and the ground index.
2. **Two models by season.** Rainy season November to April, dry season May
   to October, each with its own three weights. A second reading uses the
   published study's season, April to October, as the dry season.
3. **Two models by weather.** Dry days (under 1 mm in three days) with the
   ground index alone; rain days with rain and the ground index.
4. **One model with one more term**, rain multiplied by the ground index, so
   that rain can count for more on dry ground.

Also, to see whether the two seasons really differ: one model in which the
weights on rain and the ground index are allowed to differ by season, with a
90% range for each difference (2,000 re-draws within group, seed 20261212).

## Reading

By `adoption-rule.md`: a structure is adopted only if it raises the ranking
score on hidden years by 0.01 or more on the same tests, with neither group
more than 0.01 lower. Four alternatives are tried, so a pass by one of them
on one reading would be reported with that count. Splitting halves the tests
behind each weight, so a split model can do worse even if the seasons differ.

## Results

Run 12 December 2026 by Claude Fable 5.2; not recomputed by a second model.
Tests: 240 in the dry season (70% failed) and 208 in the rainy season (59%);
331 on dry days and 117 on rain days (77% failed).

| Structure | All 448 | County | Surfrider | Change, all |
|---|---|---|---|---|
| One model (as now) | 0.708 | 0.733 | 0.680 | |
| Two by season, May to October dry | 0.697 | 0.717 | 0.673 | -0.011 |
| Two by season, April to October dry | 0.703 | 0.723 | 0.678 | -0.005 |
| Two by weather, dry days with the ground index alone | 0.705 | 0.725 | 0.680 | -0.002 |
| Two by weather, both inputs in each | 0.699 | 0.720 | 0.674 | -0.009 |
| One model with rain multiplied by the ground index | 0.706 | 0.731 | 0.680 | -0.002 |

Whether the seasons differ, in one model with separate weights by season
(dry season minus rainy, 90% range): level -0.89 (-3.33 to 0.94); weight on
rain -0.21 (-0.73 to 0.76); weight on the ground index 0.61 (-0.40 to 1.91).
The weight on rain multiplied by the ground index: -0.25 (-0.83 to 0.20).

How well the one model ranks each part of the record: dry season 0.626,
rainy season 0.744; dry days 0.675, rain days 0.745.

## Reading, by the rule

No alternative is adopted. Every one scored lower than the one model, by
0.002 to 0.011, and none of the differences between the seasons' weights can
be told from zero. The one model ranks days less well in the dry season and
on dry days than in the rainy season and on rain days; a separate model for
those days did not improve that.

File: `docs/review/two_models_scores.csv`.

# Is there a threshold in the ground index, as there seems to be in rain?

Written 12 December 2026, before the run. An exploration.

- **Question.** Table 8 of the paper shows failures stepping up at about
  5 mm of rain. Does the share of failures change at some level of the
  ground index, or fall steadily across it?
- **Method.** (1) On the 331 dry-day tests, the share that failed in ten
  equal groups by ground index. (2) On all 448 tests, each year hidden in
  turn: the model as it is (smooth in the logarithm of the ground index)
  against a model with a single step in the ground index, the step placed
  where it fits best within each round's building years. (3) A step at 100
  added to the smooth model, with a 90% range for its weight (2,000 re-draws
  within group, seed 20261212). The same three for rain, with the step at
  5 mm.
- **Reading.** A step placed where it looks best will always look good on
  the tests it was chosen from, which is why (2) chooses it inside each
  round. A threshold is supported only if the step model scores as well as
  the smooth one on hidden years, or the added step's range excludes zero.

**Results.** Run 12 December 2026 by Claude Fable 5.2; not recomputed by a
second model.

*Dry-day tests in ten equal groups by ground index (33 or 34 tests each),
driest to wettest: share that failed.* 76%, 79%, 73%, 73%, 64%, 55%, 58%,
58%, 33%, 33%. The model's average chance for the same groups: 83%, 78%,
75%, 70%, 63%, 57%, 50%, 45%, 41%, 36%. The last two groups have a ground
index above about 90.

*All tests by rain over three days.* None 60% (265 tests); under 1 mm 62%
(66); 1 to 2.5 mm 55% (20); 2.5 to 5 mm 75% (20); 5 to 10 mm 86% (22); 10 to
20 mm 71% (17); 20 to 40 mm 81% (26); 40 mm and over 100% (12).

*A step in place of the smooth form, placed inside each round.* Smooth (as
now) 0.708. A single step in the ground index 0.646, with the step chosen at
100, 40, 100, 10 and 100 in the five rounds. A single step in rain 0.690,
with the step chosen at 5, 5, 2.5, 2.5 and 5 mm.

*A step added to the smooth model.* Ground index 100 or more: weight -0.82
(-1.44 to -0.25), score -0.001. Ground index 40 or more: -0.02 (-0.72 to
0.66). Rain 5 mm or more: 0.33 (-0.92 to 1.55), score -0.004.

**Reading.** Neither input is better described by a step than by the smooth
form: both step models score lower on hidden years. For rain, the bands step
up between 2.5 and 5 mm, but the counts in each band are 17 to 26 tests and
the added step cannot be told from zero. For the ground index, failures fall
steadily across most of the range and then drop further on the wettest
ground, above an index of about 90 to 100; a step added there has a range
excluding zero but does not raise the score, and the level of 100 was picked
after seeing the paper's Table 7. A lead, not a finding.
