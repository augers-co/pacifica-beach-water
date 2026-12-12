# Every input tried against the model

Updated 12 December 2026. This is the one list of every measure that has been
tested as a possible input to the forecast model as it now stands (rain over
three days and the ground index, fitted to the county's and Surfrider's 448
creek-mouth ocean tests). The paper's count of inputs tried comes from this
file. A new test adds a row here in the same change that records its result.

The same rows are in `docs/review/inputs_tried.csv`.

## How to read it

- **Score** is the ranking score for "fail" with each year hidden in turn
  (Section 3.3 of the paper), without and with the input, on the same tests.
- **Weight** is the input's fitted weight with its 90% range from 2,000
  re-draws.
- **Outcome** follows `docs/test-plans/adoption-rule.md`: adopted at a gain
  of 0.01 or more with neither group more than 0.01 lower; a finding if the
  weight's range excludes zero and the score is not lowered; otherwise null.
- **Run by** says which AI model ran the test and whether a second one
  recomputed it.
- The notes named in the last column are in `docs/test-plans/`.

## The count

| Kind | Tests |
|---|---|
| A. Could be a forecast input; added to the model | 29 |
| B. Tried in place of one of the model's inputs | 4 |
| C. Describes the moment of sampling; not a forecast input | 5 |
| **Against the model as it stands** | **38** |
| D. Creek count on the same morning; county tests only | 5 |

Adopted: none. Besides these, an automatic selection chose from 50 candidates
(section E below). Checks that vary one of these tests (a different window of
swell directions, an earlier span of years, one group alone) are in the notes
and are not counted as separate inputs.

## A. Could be a forecast input; added to the model

These can be known in advance, so each could be part of a daily forecast.

| Input | Computed from | Tests | Score without / with | Change | Weight (90% range) | Outcome | Run by | Recorded in |
|---|---|---|---|---|---|---|---|---|
| Highest predicted high water in the 24 hours before | NOAA tide predictions | 448 | 0.708 / 0.711 | +0.003 | -1.22 per metre (-2.10 to -0.36) | Not adopted. A finding, counted with the tide | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2b` |
| Sea level above the predicted tide | NOAA observed and predicted water level, San Francisco | 397 | 0.724 / 0.723 | -0.001 | 1.40 (-1.09 to 4.22) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2b` |
| Highest observed water in the 48 hours before | NOAA observed water level, San Francisco | 398 | 0.724 / 0.719 | -0.006 | -0.70 (-1.62 to 0.25) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2b` |
| Weekend | Date of the test | 448 | 0.708 / 0.704 | -0.004 | 0.16 (-0.32 to 0.66) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2c` |
| Most recent creek-mouth ocean result public that morning | County and Surfrider results, by publication date | 445 | 0.710 / 0.704 | -0.006 | 0.12 (-0.15 to 0.42) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2d` |
| Average of the county's results posted 4 to 10 weeks earlier | County results | 448 | 0.708 / 0.710 | +0.002 | 0.63 (-0.01 to 1.32) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, follow-up` |
| Rain at a gauge on the previous day | Rain gauge | 448 | 0.708 / 0.711 | +0.003 | 0.23 (0.00 to 0.48) | Not adopted. A finding | Claude Fable 5.2 only | `pooled-selection-search.md, follow-up` |
| Falling tide at 09:00 (lower at 10:00 than at 08:00) | NOAA tide predictions | 448 | 0.708 / 0.710 | +0.002 | 0.46 (0.09 to 0.85) | Not adopted. A finding, counted with the tide | Claude Fable 5.2 only | `pooled-selection-search.md, follow-up` |
| Offshore wave height, average over 24 hours | NDBC buoy 46237 | 411 | 0.699 / 0.697 | -0.002 | -0.03 per metre (-0.42 to 0.37) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, buoy record extended` |
| Offshore wave height, highest in 72 hours | NDBC buoy 46237 | 411 | 0.699 / 0.694 | -0.005 | -0.01 per metre (-0.32 to 0.31) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, buoy record extended` |
| Offshore swell from the west and north-west only, 24 hours | NDBC buoy 46237, directions 250 to 340 degrees | 411 | 0.699 / 0.697 | -0.002 | -0.02 per metre (-0.27 to 0.23) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, buoy record extended` |
| Dry-weather flow of neighbouring creeks (groundwater stand-in) | USGS flow at three creeks down the coast | 448 | 0.708 / 0.704 | -0.004 | -0.50 (-1.08 to 0.07) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, groundwater stand-in (c)` |
| That flow, above or below normal for the date | Same | 448 | 0.708 / 0.705 | -0.003 | -0.22 (-0.71 to 0.27) | Null | Claude Fable 5.2 only | `pooled-selection-search.md, groundwater stand-in (d)` |
| Time of year (smooth season), added to rain and ground wetness | Date of the test | 448 | 0.708 / 0.693 | -0.015 | not recorded | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 1b` |
| The Coalition's creek-mouth result from 5 to 9 days earlier | Coalition results, copy on Surfrider's website | 141 | 0.703 / 0.705 | +0.002 | 0.32 (-0.24 to 0.96) | Null. Surfrider's tests scored 0.032 lower. A second reading of 'most recent' (155 tests): -0.004 | Claude Fable 5.2 only | `creek-and-ocean.md, last week's creek-mouth result` |
| Air temperature (mean and maximum) and solar energy, each averaged over the past 3, 7, 14 and 30 days; mean temperature against normal for the date over the past 7 and 30 days (14 measures, each tested alone) | Reconstructed daily weather (`wx_extra_daily`) | 448 | 0.708 / 0.688 to 0.704 | -0.004 to -0.020 | all 14 ranges include zero; largest 0.07 per standard deviation | Null, all 14 | Claude Fable 5.2 only | `weather-past-averages.md` |

## B. Tried in place of one of the model's inputs

Each replaces rain or the ground index, to see whether a different measure of the same thing does better.

| Input | Computed from | Tests | Score without / with | Change | Weight (90% range) | Outcome | Run by | Recorded in |
|---|---|---|---|---|---|---|---|---|
| Time of year in place of ground wetness | Date of the test | 448 | 0.708 / 0.687 | -0.021 | not recorded | Not adopted | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 1b` |
| November to April, yes or no, in place of ground wetness | Date of the test | 448 | 0.708 / 0.645 | -0.062 | not recorded | Not adopted | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 1b` |
| Dry-weather flow of neighbouring creeks in place of the ground index | USGS flow at three creeks down the coast | 448 | 0.708 / 0.696 | -0.012 | -1.17 (-1.55 to -0.85) | Not adopted | Claude Fable 5.2 only | `pooled-selection-search.md, groundwater stand-in (b)` |
| Rain on each of the three days separately, in place of the three-day total | Reconstructed daily rain | 448 | 0.708 / 0.705 | -0.003 | test day 0.61 (0.23 to 1.16); day before 0.44 (0.15 to 0.79); two days before 0.31 (0.03 to 0.65) | Not adopted. The three weights cannot be told apart | Claude Fable 5.2 only | `inputs-tried.md (recorded here; no earlier note)` |

## C. Describes the moment of sampling; not a forecast input

A daily forecast cannot use these, because the hour of sampling is not known in advance. They were scored the same way to learn what affects a result.

| Input | Computed from | Tests | Score without / with | Change | Weight (90% range) | Outcome | Run by | Recorded in |
|---|---|---|---|---|---|---|---|---|
| Tide height at sampling | NOAA tide predictions and the recorded sampling time | 438 | 0.709 / 0.713 | +0.004 | -0.45 per metre (-0.78 to -0.13) | A finding, but it differs between the groups: county -0.13 (-0.58 to 0.32), Surfrider -0.78 (-1.37 to -0.25) | Claude Fable 5.2 only | `pooled-reruns.md, follow-up; adoption-rule.md` |
| Tide height and direction at sampling | Same | 438 | 0.709 / 0.714 | +0.005 | height -0.46 (-0.80 to -0.14); falling 0.17 (-0.18 to 0.56) | Direction: null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2a B` |
| Tide in four states at sampling | Same | 438 | 0.709 / 0.703 | -0.006 | against High: Low 0.62 (0.12 to 1.14); Mid-incoming 0.09 (-0.38 to 0.59); Mid-outgoing 0.45 (-0.02 to 0.99) | Lowers the score | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2a A` |
| Hour of sampling | Recorded sampling time | 438 | 0.709 / 0.705 | -0.004 | 0.02 per hour (-0.06 to 0.10) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2c` |
| Hour of sampling and weekend together | Recorded sampling time; date | 438 | 0.709 / 0.701 | -0.007 | both ranges include zero | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `pooled-reruns.md, 2c` |

## D. Creek count on the same morning; not a forecast input

The creek count is not known until after the morning has passed, so it cannot be a forecast input. Tested on the county's ocean tests alone, on mornings the Coalition also sampled, before the model was pooled; the scores without the input are for those mornings and differ from 0.708. With 94 to 99 tests and three years to hide, these scores are rough.

| Input | Computed from | Tests | Score without / with | Change | Weight (90% range) | Outcome | Run by | Recorded in |
|---|---|---|---|---|---|---|---|---|
| Coalition creek-mouth count, same morning | Coalition results; county ocean tests only | 97 | 0.606 / 0.622 | +0.016 | 0.77 (-0.34 to 1.95) | Weight cannot be told from zero. Scores on 97 tests are rough | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `creek-and-ocean.md, item 2` |
| Linda Mar Bridge count, same morning | Same | 97 | 0.613 / 0.613 | 0.000 | 0.42 (-0.35 to 1.70) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `creek-and-ocean.md, item 2` |
| Sanchez Adobe count, same morning | Same | 94 | 0.611 / 0.618 | +0.007 | -0.55 (-1.82 to 0.35) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `creek-and-ocean.md, item 2` |
| Peralta Bridge count, same morning | Same | 99 | 0.608 / 0.564 | -0.044 | 0.09 (-0.85 to 0.99) | Null | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `creek-and-ocean.md, item 2` |
| Creek-mouth and Peralta Bridge counts together, same morning | Same | 97 | 0.606 / 0.634 | +0.028 | 1.25 (-0.14 to 3.18); -0.67 (-2.39 to 0.48) | Weights cannot be told from zero. Scores on 97 tests are rough | Claude Sonnet 5.5, recomputed by Claude Fable 5.2 | `creek-and-ocean.md, item 2` |

## E. Automatic selection from 50 candidates

Every candidate that can be known ahead of time went through two automatic
selection methods, with each year hidden in turn: 23 measures of rain, 11
indices built from rain, 3 of air temperature, 2 of sunshine, 1 of sea
temperature, 5 of waves, 3 of the tide at a fixed 09:00, and 2 for the time
of year. The candidates, and how often each was chosen, are in
`docs/review/pooled_selection_inputs.csv`.

| Model | Score, each year hidden | Score, forward in time |
|---|---|---|
| Two-input model | 0.708 | 0.683 |
| Stepwise selection | 0.671 | 0.689 |
| Logistic selection | 0.646 | 0.683 |

Neither selected model is adopted. Run by Claude Fable 5.2 only. Recorded in
`pooled-selection-search.md`.

## F. Tried on the county's tests against the earlier model, and not rerun

These were tested before the county's and Surfrider's tests were combined.
They have not been rerun against the model as it stands and are not in the
count above.

| Input | Result | Recorded in |
|---|---|---|
| A volunteer rain gauge in place of the reconstructed rain | 0.710 against 0.726 | `v0.2-rain-source.md` |
| An automated rain gauge in place of the reconstructed rain | 0.709 against 0.709, on the 210 tests it covers | `v0.2-automated-gauge.md` |
| Rain counted hour by hour | 0.722 against 0.726 | `v0.2-rain-source.md` |
| Recent results by age and source, several versions | None improved the forecast | `v0.2-recent-results.md` |
| Tide state and sea level | Rerun on the pooled tests; see sections A and C | `v0.2-tide-state.md`, `v0.2-tide-sea-level.md` |
| The Coalition's creek-mouth result from 5 to 9 days earlier | Gains of 0.013 and 0.006 on two readings (97 and 110 mornings). Rerun on the pooled tests; see section A | `creek-and-ocean.md`, item 3 |

Earlier work, on earlier versions of the model, is in `docs/findings-v1.md`
to `findings-v9.md`. It was not re-read for this list.

## F2. Looks at part of the record

Explorations on the dry days or the dry season alone, not tests against the model on all 448 tests, and not in the count above.

| Look | Result | Recorded in |
|---|---|---|
| About twenty measures added to the ground index on dry days (12 December 2026) | None raised the score by 0.01 on the 331 dry-day tests. One lead on the 236 tests dry for a week: rain over the past 14 days, +0.015. | `pooled-selection-search.md` |
| The 14 past-weather measures on the dry season and on dry days | All lowered the score. | `weather-past-averages.md` |
| Past temperature and sunshine in place of the ground index | Best 0.688 (maximum temperature over 60 days) against 0.708. | `weather-past-averages.md` |

## G. Other shapes for the model

Tested 12 December 2026 against the one model on all 448 tests; not counted
among the inputs above. None adopted. Recorded in `two-models.md`. Run by
Claude Fable 5.2 only.

| Shape | Score, each year hidden | Change |
|---|---|---|
| Two models by season, May to October as the dry season | 0.697 | -0.011 |
| Two models by season, April to October as the dry season | 0.703 | -0.005 |
| Two models by weather: dry days with the ground index alone, rain days with both inputs | 0.705 | -0.002 |
| Two models by weather, both inputs in each | 0.699 | -0.009 |
| One model with rain multiplied by the ground index | 0.706 | -0.002 |

## Notes

- **Rain on each day separately.** This test had been run but not written
  down. Rerun 11 December 2026 for this list: three terms, ln(1 + rain) for
  the test day, the day before and two days before, in place of the
  three-day total. County 0.728 against 0.733; Surfrider 0.681 against
  0.680. For one test the three daily values add to 3.3 mm more or less than
  the three-day total saved in `pooled_reruns_tests.csv`; not traced.
- **Earlier counts.** `adoption-rule.md` gave 17 inputs tried one at a time
  and one in place of the ground index; the paper's draft gave fifteen. Both
  were counted by hand at different times. This list replaces them.
- **What has one run only.** Rows marked "Claude Fable 5.2 only" have not
  been recomputed by a second model.
