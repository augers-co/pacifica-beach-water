# Test plan: do creek results relate to ocean results on the same morning?

Written 11 December 2026, before any of the results below were computed. This
is research toward the model that will be shared as version 0.1.

## Question

When San Pedro Creek carries more enterococcus, does the ocean at the creek
mouth (county station 5), and 200 yards north at the pump station (county
station 7), carry more that morning? Does that hold on dry days, and once rain
and ground wetness are accounted for? And could last week's creek result help
forecast this week's ocean test?

## Data

- **Creek:** the Linda Mar Water Quality Coalition's enterococcus results at
  its four sites (Linda Mar Bridge, Sanchez Adobe, Peralta Bridge, creek
  mouth), from the copy on Surfrider's Blue Water Task Force site (table
  `bwtf_lindamar`, sites named "... - LM Water Quality Coalition"), 8 July 2024
  onward. One result per site per day (the highest).
- **Ocean, station 5:** the county's enterococcus results in `ceden_raw`
  (through 19 October 2026). One per day (the highest).
- **Ocean, station 7:** the county's enterococcus results as gathered in the
  Coalition's spreadsheets (`data/lmwq/`, read with `pipeline/parse_lmwq.py`),
  leaving out 30 March 2026, where the entries are negative.
- Mornings are paired by calendar date. Rain over three days and the ground
  index are attached from the database as `pipeline/forecast_rule.py` does.
- A dry morning has under 1 mm of rain in the three days. A test fails above
  104.

Reported first: the number of paired mornings for each creek site with each
ocean station, by year, and how many are dry.

## What is measured

Counts are compared on a log10 scale, with values under 1 set to 1.

1. **Same morning, no model.** For each creek site against each ocean
   station: the rank correlation (Spearman) of the two counts, on all paired
   mornings and on dry mornings, with a 90% range from 2,000 random re-draws
   (seed 20261211). And a plain table for the creek mouth: of the mornings the
   creek mouth was above its own middle value, what share of ocean tests
   failed; of the mornings it was below, what share.
2. **Same morning, rain and ground wetness accounted for.** For station 5: the
   current model's equation, refitted on the paired mornings, with log10 of
   the creek-mouth count added. Reported: the new weight with its 90% range,
   and the ranking score with each year hidden in turn (2024, 2025, 2026),
   beside the same equation without the creek term on the same mornings. The
   same again with each upstream site in place of the creek mouth, and with
   the creek mouth and Peralta Bridge together. This describes; it is not a
   forecast, because the creek result is not known in advance.
3. **Last week's creek result as a forecast input.** For station 5: the same
   comparison using the creek-mouth result from the Coalition's previous
   sampling day (5 to 9 days earlier) in place of the same morning's.
4. **Station 7.** The same-morning correlations of item 1 are the main result.
   Because station 7 failed only seven times, no equation is fitted for it.
   The creek-mouth count on the mornings station 7 failed is listed beside its
   typical (geometric mean) level on the mornings station 7 passed.

## How the result is read (set now)

- Item 1 shows an association if the 90% range of the correlation excludes
  zero. An association on dry mornings counts for more, because on wet
  mornings rain raises creek and ocean together.
- Item 2 shows that the creek tells something about the ocean beyond rain and
  ground wetness if the new weight's 90% range excludes zero.
- Item 3 supports last week's creek result as a model input only if the
  hidden-year ranking score rises by at least 0.01 on the same mornings.

The record covers about two and a half years and about a hundred mornings.
With three years to hide in turn, the hidden-year scores are rough. An
association would not show that the creek causes the ocean result: the two can
share a cause.

## Results

Run on 11 December 2026, after this plan was written, by Claude Sonnet 5.5.
The creek-mouth correlations with station 5 were recomputed independently by
Claude Fable 5.2 and agree. Item 3 was also recomputed, with a different
reading of the plan and a different answer; both are given below.

**Paired mornings.** Station 5 with the creek mouth: 97 (78 dry); by year 20,
41 and 36. Station 7 with the creek mouth: 93 (74 dry). The other creek sites
have 90 to 99 pairs with each station. Station 7 has 97 usable mornings and 7
failures, as in the earlier analysis.

**1. Same morning, no model: rank correlation with station 5 (90% range).**

| Creek site | All mornings | Dry mornings |
|---|---|---|
| Creek mouth | 0.35 (0.16 to 0.50) | 0.21 (0.02 to 0.40) |
| Peralta Bridge | 0.20 (0.03 to 0.37) | 0.04 (-0.15 to 0.23) |
| Sanchez Adobe | 0.09 (-0.11 to 0.28) | 0.00 (-0.21 to 0.20) |
| Linda Mar Bridge | 0.24 (0.05 to 0.42) | 0.10 (-0.11 to 0.31) |

When the creek mouth was above its middle value (317), 32 of 48 station 5
tests failed (67%); when below, 23 of 48 (48%).

**4. Station 7 (rank correlation, 90% range).** Creek mouth: 0.13 (-0.06 to
0.31) on all mornings, -0.06 (-0.26 to 0.14) on dry mornings. Peralta Bridge:
0.19 (0.01 to 0.36) on all mornings, 0.12 (-0.09 to 0.31) on dry. The other
two sites' ranges include zero. On six mornings station 7 failed and the creek
mouth was sampled; the creek mouth read 4,106, 10,462, 717, 15,531, 148 and
789, against a typical (geometric mean) 278 on the 87 mornings station 7
passed. When the creek mouth was above its middle value, 5 of 46 station 7
tests failed; when below, 1 of 46.

**2. Same morning, rain and ground wetness accounted for (station 5).**

| Creek term added | Mornings | Weight (90% range) | Hidden-year score with / without |
|---|---|---|---|
| Creek mouth | 97 | 0.77 (-0.34 to 1.95) | 0.622 / 0.606 |
| Linda Mar Bridge | 97 | 0.42 (-0.35 to 1.70) | 0.613 / 0.613 |
| Sanchez Adobe | 94 | -0.55 (-1.82 to 0.35) | 0.618 / 0.611 |
| Peralta Bridge | 99 | 0.09 (-0.85 to 0.99) | 0.564 / 0.608 |
| Creek mouth and Peralta Bridge | 97 | 1.25 (-0.14 to 3.18); -0.67 (-2.39 to 0.48) | 0.634 / 0.606 |

**3. Last week's creek-mouth result as a forecast input (station 5).** The
plan's wording allowed two readings. Taking the Coalition's most recent
earlier sample and using it only if it was 5 to 9 days old (97 mornings): the
weight is 0.50 (-0.20 to 1.28) and the hidden-year score rises from 0.640 to
0.654, a gain of 0.013. Taking the latest creek-mouth sample from 5 to 9 days
earlier, whether or not a more recent one exists (110 mornings): the score
rises from 0.680 to 0.686, a gain of 0.006.

**Reading, by the rules set above.**

- Item 1: the creek mouth and station 5 rise and fall together on the same
  morning, on all mornings and, more weakly, on dry mornings alone (the lower
  end of that range is 0.02). The upstream sites show an association with
  station 5 only when wet mornings are included, or not at all.
- Item 2: once rain and ground wetness are in the equation, no creek site's
  weight has a range that excludes zero. On about a hundred mornings, the
  creek does not show something about station 5 beyond what rain and ground
  wetness show.
- Item 3: the 0.01 gain is met under one reading (0.013) and not under the
  other (0.006), and the weight's range includes zero in both. This does not
  support adding last week's creek result to the model.
- Station 7: no clear same-morning association with the creek mouth. On five
  of the six paired mornings station 7 failed, the creek mouth was well above
  its typical level; six mornings are too few to rest on.

The record is about two and a half years. An association does not show that
the creek causes the ocean result.

Noted by the agent: different creek sites sometimes report exactly the same
count on a date (Peralta Bridge and the creek mouth on 6 of 120 shared dates).
The test reports values in fixed steps, which may explain it.

Files: `docs/review/creek_ocean_pairs.csv`, `creek_ocean_correlations.csv`,
`creek_ocean_models.csv`.

## Check on the rise along the creek

Set down 11 December 2026, before it was run. The paper says the typical
dry-weather count rises between Sanchez Adobe and Peralta Bridge. That rests
on two typical values. Before the rise is drawn in a figure, this checks how
sure it is, using mornings when both places were sampled.

- **Data.** The Coalition's creek counts by morning in
  `docs/review/creek_ocean_pairs.csv`, with three-day rain as attached there.
  A dry morning has under 1 mm of rain in the three days before.
- **For each pair of neighbouring places** (Linda Mar Bridge to Sanchez Adobe;
  Sanchez Adobe to Peralta Bridge; Peralta Bridge to the creek mouth), on
  mornings when both were sampled: the number of mornings; the share on which
  the downstream count was higher, lower and equal; and the typical ratio of
  downstream to upstream (the geometric mean of the morning-by-morning
  ratios), with a 90% range from 2,000 re-draws of the mornings (seed
  20261211). Reported for dry mornings and for all mornings.
- **For each place:** the typical dry-weather count (geometric mean) with a
  90% range from the same re-draws, and the number of dry mornings.
- **How it is read.** A rise between two places is supported if the 90% range
  of the dry-morning ratio lies wholly above 1. Otherwise it is reported as
  not distinguishable from no change.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. Mornings from 8 July 2024 to 16 November 2026, from the copy of
the Coalition's results on Surfrider's website. The morning of 30 March 2026
is left out, as elsewhere.

| From | To | Dry mornings | Downstream higher | Typical ratio (90% range) |
|---|---|---|---|---|
| Linda Mar Bridge | Sanchez Adobe | 89 | 61% | 1.02 (0.84 to 1.24) |
| Sanchez Adobe | Peralta Bridge | 90 | 73% | 1.62 (1.42 to 1.83) |
| Peralta Bridge | Creek mouth | 92 | 41% | 0.85 (0.73 to 0.99) |

On all mornings the ratios are 1.09 (0.91 to 1.31), 1.60 (1.42 to 1.83) and
0.93 (0.82 to 1.05).

Typical dry-weather count (90% range): Linda Mar Bridge 203 (167 to 246),
Sanchez Adobe 207 (175 to 245), Peralta Bridge 335 (283 to 395), creek mouth
277 (234 to 327). These are a little below the figures from the Coalition's
spreadsheets quoted in the paper (212, 218, 363, 277).

**Reading, by the rule set above.** The rise between Sanchez Adobe and Peralta
Bridge is supported: on dry mornings the count at Peralta Bridge was typically
1.6 times the count at Sanchez Adobe, and the range lies wholly above 1. It
held in each year (1.51 in 2024, 1.74 in 2025, 1.55 in 2026). Between Linda
Mar Bridge and Sanchez Adobe there is no change that can be told from none.
Between Peralta Bridge and the creek mouth the count falls slightly on dry
mornings.

Files: `docs/review/creek_rise_between_sites.csv`,
`creek_sites_typical_counts.csv`.

## The same check on E. coli

Set down 11 December 2026, before it was run. The Coalition reports E. coli
as well as enterococcus at its four creek sites. The check on the rise along
the creek is repeated on E. coli, to see whether the two indicators show the
same pattern.

- **Data.** E. coli counts at the Coalition's four sites from the copy on
  Surfrider's website (table `bwtf_lindamar`, column `ecoli`), one value per
  site per morning (the highest), with three-day rain from `weather_daily`.
  A dry morning has under 1 mm in the three days before. The morning of 30
  March 2026 is left out, as elsewhere.
- **Reported**, exactly as for enterococcus: for each place the typical
  dry-weather count (geometric mean) with a 90% range; for each pair of
  neighbouring places the number of dry mornings with both, the share on
  which the downstream count was higher, and the typical ratio with a 90%
  range (2,000 re-draws, seed 20261211); the Sanchez Adobe to Peralta Bridge
  ratio by year.
- **Like for like.** The enterococcus ratios recomputed on only the mornings
  that also have E. coli at both places.
- **Also:** on mornings with both indicators at the same place, how closely
  the two move together (rank correlation), and the share of dry-morning E.
  coli counts above 320, the figure the project's notes give for fresh water.
- **How it is read.** As before: a rise is supported if the 90% range of the
  dry-morning ratio lies wholly above 1.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. In the copy on Surfrider's website the Coalition's E. coli
counts begin on 20 January 2025: 94 mornings to 16 November 2026, 72 of them
dry.

| From | To | E. coli: dry mornings, ratio (90% range) | Enterococcus: dry mornings, ratio (90% range) |
|---|---|---|---|
| Linda Mar Bridge | Sanchez Adobe | 68, 0.80 (0.58 to 1.12) | 89, 1.02 (0.84 to 1.24) |
| Sanchez Adobe | Peralta Bridge | 72, 1.81 (1.45 to 2.30) | 90, 1.62 (1.41 to 1.85) |
| Peralta Bridge | Creek mouth | 71, 0.68 (0.54 to 0.84) | 92, 0.85 (0.73 to 0.99) |

On the mornings that have both indicators, the enterococcus ratios are 1.01,
1.64 and 0.75. The E. coli count at Peralta Bridge was higher than at Sanchez
Adobe on 68% of dry mornings (enterococcus 73%). By year, the E. coli ratio
for that stretch was 2.15 in 2025 and 1.49 in 2026.

Typical dry-weather E. coli count (90% range): Linda Mar Bridge 170 (127 to
227), Sanchez Adobe 140 (114 to 174), Peralta Bridge 254 (207 to 312), creek
mouth 171 (132 to 219).

**Reading, by the rule set above.** E. coli shows the same pattern as
enterococcus: no change that can be told from none between Linda Mar Bridge
and Sanchez Adobe, a supported rise between Sanchez Adobe and Peralta Bridge,
and a fall between Peralta Bridge and the creek mouth.

On the same morning at the same place the two indicators move together
moderately (rank correlation 0.71 at Linda Mar Bridge, 0.44 at Sanchez Adobe,
0.45 at Peralta Bridge, 0.53 at the creek mouth).

How often a dry-morning count is over a limit depends on the indicator. E.
coli over 320, the figure for fresh water: 32%, 15%, 39% and 32% at the four
places, from upstream to the creek mouth. Enterococcus over 104, the ocean
figure: 73%, 80%, 96% and 91%.

Files: `docs/review/creek_rise_between_sites_both_indicators.csv`,
`creek_sites_typical_counts_both_indicators.csv`.

## The same check on the Coalition's own spreadsheets

Written 11 December 2026, before the run. The checks above use the copy of the
Coalition's results on Surfrider's website. The Coalition's own spreadsheets
(`data/lmwq/`, table `lmwq_long`) hold E. coli from 25 November 2024 to 16
November 2026 and enterococcus from 5 January to 14 September 2026 only.

- **Question.** Do the spreadsheets show the same pattern along the creek as
  the website copy, for each indicator?
- **Method.** Same as above: dry mornings (under 1 mm in the three days
  before), geometric mean of the morning-by-morning ratio of each place to the
  next one upstream, 90% range from 2,000 re-draws (seed 20261211). Then the
  website copy on exactly the mornings the spreadsheets cover, and how closely
  the two sources' counts agree for the same place and morning.
- **Reading.** Same rule: a rise is supported if the whole 90% range of the
  dry-morning ratio is above 1. The spreadsheets' enterococcus record is one
  year, so its ranges will be wide; a range that includes 1 there is "not
  shown on this record", not "absent".

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. Dry mornings here are those with `prev3` under 1 mm in
`rain_context`; that gives 95 dry mornings for the website copy's Sanchez
Adobe to Peralta Bridge enterococcus pairs where the check above had 90, and a
ratio of 1.64 where it had 1.62. The difference in the dry-morning rule was
not traced.

*How closely the two sources agree, same place and morning.* Enterococcus:
144 pairs, 95% identical, rank correlation 0.97. E. coli: 373 pairs, 98%
identical, rank correlation 1.00. The spreadsheets have 8 E. coli mornings
(25 November 2024 to mid-January 2025) and 1 enterococcus morning that the
website copy lacks. A few entries differ in ways that look like copying
slips: on 11 May 2026 the four enterococcus counts sit against different
places in the two sources, and on 20 July 2026 at Peralta Bridge the
enterococcus and E. coli counts (450 and 146) are the other way round.
Which source is right was not determined.

*Dry-morning ratio of each place to the next one upstream (90% range).*

| Indicator | Source | Linda Mar Bridge to Sanchez Adobe | Sanchez Adobe to Peralta Bridge | Peralta Bridge to creek mouth |
|---|---|---|---|---|
| E. coli | Spreadsheets (80 mornings) | 0.81 (0.59 to 1.09) | 1.81 (1.44 to 2.31) | 0.68 (0.54 to 0.84) |
| E. coli | Website copy | 0.83 (0.61 to 1.11) | 1.82 (1.46 to 2.27) | 0.70 (0.56 to 0.88) |
| Enterococcus | Spreadsheets (32 mornings, 2026) | 1.69 (1.30 to 2.17) | 1.50 (1.25 to 1.84) | 0.66 (0.53 to 0.81) |
| Enterococcus | Website copy, same mornings | 1.70 (1.30 to 2.18) | 1.55 (1.26 to 1.94) | 0.70 (0.55 to 0.87) |
| Enterococcus | Website copy, whole record (about 95) | 1.02 (0.83 to 1.26) | 1.64 (1.43 to 1.88) | 0.84 (0.71 to 0.99) |

**Reading.** The two sources give the same result wherever they overlap. The
rise between Sanchez Adobe and Peralta Bridge is supported in both sources
and both indicators.

*By year (website copy, dry mornings).* The stretch between Linda Mar Bridge
and Sanchez Adobe is not steady from year to year. Enterococcus: 1.16 (0.77
to 1.74) in 2024, 0.69 (0.48 to 0.99) in 2025, 1.41 (1.05 to 1.86) in 2026.
E. coli: 0.58 (0.37 to 0.90) in 2025, 1.17 (0.78 to 1.71) in 2026. The typical
count at Linda Mar Bridge was lower in 2026 (enterococcus 151 against 299 in
2025; E. coli 112 against 276). The stretch between Sanchez Adobe and Peralta
Bridge rose in every year: enterococcus 1.48, 1.87, 1.51; E. coli 2.19, 1.51;
every range above 1. The by-year look at the upper stretch was not in the
plan and is exploratory.

Files: `docs/review/creek_rise_spreadsheets_vs_website.csv`,
`creek_sources_agreement.csv`, `creek_sites_typical_counts_spreadsheets.csv`,
`creek_rise_by_year.csv`.

## The rise along the creek in wet weather

Written 11 December 2026, before the run.

- **Question.** Does the pattern along the creek change on wet mornings?
- **Method.** Website copy, both indicators. Mornings split by rain in the
  three days before (`prev3` in `rain_context`): dry (under 1 mm), some rain
  (1 to under 10 mm), and heavier rain (10 mm or more). For each group: the
  typical count at each place, and the ratio of each place to the next one
  upstream with a 90% range (2,000 re-draws, seed 20261211).
- **Reading.** Wet mornings are few, so ranges will be wide. A ratio whose
  range includes 1 is "not shown", not "absent". A difference between wet and
  dry counts as shown only if the wet range lies wholly outside the dry range.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model. Website copy. Mornings: about 95 dry, 12 with some rain, 10 to
12 with heavier rain (enterococcus); 77, 9 and 9 (E. coli).

*Typical enterococcus count (90% range), upstream to downstream.*

| Mornings | Linda Mar Bridge | Sanchez Adobe | Peralta Bridge | Creek mouth |
|---|---|---|---|---|
| Dry | 221 (180 to 278) | 226 (188 to 275) | 369 (307 to 451) | 294 (242 to 356) |
| Some rain | 186 (131 to 274) | 229 (172 to 304) | 345 (283 to 422) | 343 (237 to 492) |
| Heavier rain | 1,050 (450 to 2,560) | 1,310 (550 to 3,130) | 1,890 (850 to 4,250) | 3,110 (1,510 to 6,440) |

The dry row is higher than in the check above (203, 207, 335, 277), which
used 90 dry mornings to this run's 95. The difference in the dry-morning rule
has still not been traced.

*Ratio of each place to the next one upstream (90% range).*

| Indicator | Mornings | Linda Mar Bridge to Sanchez Adobe | Sanchez Adobe to Peralta Bridge | Peralta Bridge to creek mouth |
|---|---|---|---|---|
| Enterococcus | Dry | 1.02 (0.82 to 1.25) | 1.64 (1.42 to 1.88) | 0.84 (0.72 to 0.98) |
| Enterococcus | Some rain | 1.23 (0.94 to 1.57) | 1.46 (1.18 to 1.78) | 0.99 (0.79 to 1.22) |
| Enterococcus | Heavier rain | 1.34 (0.79 to 2.31) | 1.38 (0.81 to 2.47) | 1.65 (1.31 to 2.11) |
| E. coli | Dry | 0.83 (0.61 to 1.12) | 1.82 (1.46 to 2.27) | 0.70 (0.56 to 0.87) |
| E. coli | Some rain | 1.04 (0.58 to 1.96) | 1.52 (0.85 to 3.03) | 0.95 (0.59 to 1.54) |
| E. coli | Heavier rain | 1.56 (0.90 to 2.65) | 1.10 (0.80 to 1.53) | 1.20 (0.61 to 2.08) |

**Reading, by the rule set above.** With some rain the pattern is the same as
in dry weather. After heavier rain counts are several times higher at every
place. One difference from dry weather is shown: for enterococcus the count
rises between Peralta Bridge and the creek mouth after heavier rain (range
wholly above the dry range), where in dry weather it falls. For the stretch
between Sanchez Adobe and Peralta Bridge after heavier rain, the rise is not
shown on about ten mornings, and a difference from dry weather is not shown
either.

Files: `docs/review/creek_rise_wet_and_dry.csv`,
`creek_sites_typical_counts_wet_and_dry.csv`.

## Correction: one rain rule for all the creek checks

11 December 2026. The mismatch noted above is traced. The first two creek
checks counted rain as the forecast does: the test day and the two days
before it (`rain3`, from `weather_daily`), leaving out 30 March 2026. The
spreadsheet check, the by-year check and the wet-weather check counted rain
over the three days before the test day, not the test day itself (`prev3`),
and did not leave out 30 March 2026. That was a slip, not a choice. All of
them are rerun here with the forecast's rule, which is the one the paper
uses. **The tables in the three sections above are superseded by this one.**
With this rule the typical dry-weather counts in the figure (203, 207, 335,
277) are reproduced exactly.

Bands: dry is under 1 mm, some rain 1 to under 10 mm, heavier rain 10 mm or
more. Website copy unless stated. Ratio of each place to the next one
upstream, with its 90% range and the number of mornings.

| Indicator | Mornings | Linda Mar Bridge to Sanchez Adobe | Sanchez Adobe to Peralta Bridge | Peralta Bridge to creek mouth |
|---|---|---|---|---|
| Enterococcus | Dry | 1.02 (0.83 to 1.25), 89 | 1.62 (1.42 to 1.84), 90 | 0.85 (0.73 to 0.98), 92 |
| Enterococcus | Dry, spreadsheets (2026) | 1.66 (1.35 to 2.08), 27 | 1.53 (1.23 to 1.92), 27 | 0.68 (0.56 to 0.82), 27 |
| Enterococcus | Dry, website copy, same mornings | 1.67 (1.34 to 2.13), 26 | 1.60 (1.27 to 2.06), 26 | 0.73 (0.60 to 0.90), 26 |
| Enterococcus | Dry, 2024 | 1.06 (0.69 to 1.61), 17 | 1.51 (1.08 to 2.14), 18 | 1.20 (0.89 to 1.61), 19 |
| Enterococcus | Dry, 2025 | 0.79 (0.56 to 1.08), 39 | 1.74 (1.44 to 2.12), 38 | 0.72 (0.56 to 0.92), 39 |
| Enterococcus | Dry, 2026 | 1.35 (1.03 to 1.76), 33 | 1.55 (1.26 to 1.89), 34 | 0.84 (0.67 to 1.07), 34 |
| Enterococcus | Some rain | 1.28 (0.72 to 2.17), 15 | 1.67 (1.10 to 3.04), 14 | 1.02 (0.85 to 1.20), 14 |
| Enterococcus | Heavier rain | 1.41 (0.84 to 2.32), 11 | 1.39 (0.85 to 2.36), 11 | 1.55 (1.24 to 1.97), 13 |
| E. coli | Dry | 0.80 (0.57 to 1.09), 68 | 1.81 (1.44 to 2.30), 72 | 0.68 (0.54 to 0.85), 71 |
| E. coli | Dry, spreadsheets | 0.79 (0.57 to 1.07), 72 | 1.79 (1.42 to 2.30), 76 | 0.66 (0.52 to 0.83), 76 |
| E. coli | Dry, 2025 | 0.57 (0.36 to 0.89), 36 | 2.15 (1.63 to 2.83), 38 | 0.97 (0.76 to 1.25), 37 |
| E. coli | Dry, 2026 | 1.17 (0.77 to 1.72), 32 | 1.49 (1.05 to 2.21), 34 | 0.46 (0.32 to 0.66), 34 |
| E. coli | Some rain | 0.71 (0.46 to 1.08), 11 | 2.03 (1.30 to 3.32), 12 | 1.26 (0.83 to 1.91), 12 |
| E. coli | Heavier rain | 2.10 (1.12 to 4.12), 9 | 1.04 (0.77 to 1.43), 10 | 1.01 (0.52 to 1.87), 10 |

Typical enterococcus count, upstream to downstream: dry 203, 207, 335, 277;
some rain 304, 390, 665, 594; heavier rain 905, 1,170, 1,700, 2,630. E. coli:
dry 170, 140, 254, 171; some rain 226, 180, 366, 460; heavier rain 292, 721,
749, 758.

**What changes in the readings.**

- The rise between Sanchez Adobe and Peralta Bridge on dry mornings: no
  change. Supported in both indicators, both sources and every year.
- The two sources agree: no change.
- Some rain: with rain on the test day now counted, typical counts on these
  mornings are about one and a half to twice the dry-weather counts (ranges
  wide), not "about the same" as first written. The rise between Sanchez
  Adobe and Peralta Bridge is still supported on these mornings in both
  indicators.
- Heavier rain: counts several times higher at every place; the rise between
  Sanchez Adobe and Peralta Bridge is not shown on about ten mornings; for
  enterococcus the count rises between Peralta Bridge and the creek mouth
  (1.55, range above the dry range). No change in reading.
- Upper stretch by year (exploratory): enterococcus rose between Linda Mar
  Bridge and Sanchez Adobe in 2026 (1.35, 1.03 to 1.76); the 2025 fall is
  shown for E. coli (0.57, 0.36 to 0.89) but the enterococcus range for 2025
  now includes 1.

Files: `docs/review/creek_rise_all_checks_one_rule.csv`,
`creek_typical_counts_all_checks_one_rule.csv`.

## Last week's creek-mouth result as a forecast input, on the pooled tests

Written 11 December 2026, before the run. Item 3 above tested this against the
county's tests alone (97 mornings), before the model was pooled and before the
adoption rule was set, and its two readings gave gains of 0.013 and 0.006.
This reruns it against the model as it now stands.

- **Tests.** The pooled county and Surfrider tests in
  `docs/review/pooled_reruns_tests.csv` that have a Coalition creek-mouth
  enterococcus result (website copy, highest per day, 30 March 2026 left out)
  from 5 to 9 days earlier.
- **Two readings, as before.** (A) the Coalition's most recent earlier
  creek-mouth sample, used only if it is 5 to 9 days old. (B) the latest
  creek-mouth sample from 5 to 9 days earlier, whether or not a more recent
  one exists.
- **Method.** Rain and ground index as in the model, with and without one
  added term, log10 of that creek-mouth count. Each year hidden in turn, both
  fitted on the same tests. Score for all tests and for each group. Weight
  with a 90% range from 2,000 re-draws within group (seed 20261211).
- **Reading.** By `adoption-rule.md`: adopted at a gain of 0.01 or more with
  neither group more than 0.01 lower; a finding if the weight's range
  excludes zero and the score is not lowered; otherwise a null result. Two
  years and a part-year are hidden in turn, so the scores are rough.

**Results.** Run 11 December 2026 by Claude Fable 5.2; not recomputed by a
second model.

| Reading | Tests (county, Surfrider) | Weight (90% range) | Score without / with, all | County | Surfrider |
|---|---|---|---|---|---|
| A | 141 (97, 44) | 0.32 (-0.24 to 0.96) | 0.703 / 0.705 | 0.658 / 0.672 | 0.821 / 0.789 |
| B | 155 (109, 46) | 0.29 (-0.25 to 0.89) | 0.721 / 0.717 | 0.688 / 0.694 | 0.818 / 0.795 |

**Reading, by the rule.** A null result on both readings: the gain is under
0.01 (0.002 and -0.004), the Surfrider score falls by more than 0.01, and the
weight's range includes zero. About 150 tests over two and a half years
cannot rule out a small real effect. This is one more input tried.

File: `docs/review/creek_last_week_pooled.csv`.

## The Coalition's human-marker readings beside weather and bacteria counts

Written 12 December 2026, before the comparison was run. The Coalition's
chart of its HF183 readings (its PCR web page and its study of 29 May 2026)
gives eight sampling dates and five places, with rain days starred. No
table of the values is published.

- **Values.** Read off the chart image by measuring each bar's height in
  pixels against the chart's own gridlines. These are estimates of what the
  chart shows, not the Coalition's numbers, and small bars near the
  threshold line are the least certain.
- **Set beside each date and place:** rain on the day, over three days and
  over the 7, 14 and 30 days before; the ground index; mean air temperature
  over the 7 days before and against normal; and the Coalition's
  enterococcus and E. coli counts at the same place that morning.
- **Comparison.** For each of the three places with readings above the
  threshold (Sanchez Adobe, Peralta Bridge, creek mouth): rank correlation of
  the marker with each weather measure and with each bacteria count across
  the eight dates, and the marker on dry dates against rain dates.
- **Reading.** Eight dates, three of them dry, cannot support a finding.
  With eight points a rank correlation must be about 0.64 or more in size
  for a 90% range to exclude zero, and several measures are tried. Results
  are a description of eight days.

**Results.** Run 12 December 2026 by Claude Fable 5.2; not recomputed by a
second model. Files: `docs/review/hf183_read_off_chart.csv`,
`hf183_with_weather.csv`, `hf183_with_bacteria_counts.csv`,
`hf183_rank_correlations.csv`.

*Values read off the chart (copies per 100 mL, to the nearest 5; the chart's
scale is 4.83 per pixel and its threshold line sits at about 86 to 100).*

| Date | Coalition's rain star | Sanchez Adobe | Peralta Bridge | Creek mouth | Linda Mar Bridge |
|---|---|---|---|---|---|
| 7 Jul 2025 | | 100 | 60 | 30 | small |
| 15 Sep 2025 | | 30 | 0 | small | 20 |
| 13 Oct 2025 | rain | 60 | 60 | 285 | 0 |
| 5 Jan 2026 | rain | 425 | 300 | 405 | 20 |
| 16 Feb 2026 | rain | 380 | 325 | 700 | 70 |
| 13 Apr 2026 | rain | 300 | 980 | 2,935 | 0 |
| 21 Apr 2026 | rain | 1,085 | 365 | 4,205 | 40 |
| 18 May 2026 | | 815 | 190 | 600 | 0 |

Bars too small to measure are entered as "small" or 0. The upstream control
(South Fork, in the park) is at or near zero throughout. The Coalition's
stars agree with the project's rain record on all eight dates.

*The project's records for the same dates.* Rain over three days: 0, 0, 7,
49, 49, 28, 38, 0 mm. Ground index: 10, 4, 14, 100, 82, 69, 78, 73. Mean
temperature over the 7 days before: 13.5, 17.3, 16.7, 11.2, 11.8, 13.3,
13.5, 13.6 C.

*Rank correlation of the marker with each measure across the eight dates.*

| Measure | Sanchez Adobe | Peralta Bridge | Creek mouth |
|---|---|---|---|
| Ground index | 0.79 | 0.66 | 0.64 |
| Rain over the 30 days before | 0.76 | 0.74 | 0.71 |
| Rain over the 14 days before | 0.60 | 0.75 | 0.69 |
| Rain over three days | 0.46 | 0.66 | 0.56 |
| Temperature over the 7 days before | -0.55 | -0.74 | -0.57 |
| Temperature against normal | 0.10 | 0.42 | 0.33 |
| Order in time (first date to last) | 0.81 | 0.69 | 0.83 |
| Enterococcus at the same place (7 dates) | -0.07 | -0.07 | 0.29 |
| E. coli at the same place (7 dates) | -0.29 | -0.05 | -0.50 |

The marker summed over the three places: 190, 30 and 1,605 on the three dry
dates (the last of them, 18 May 2026, on wet ground); 405, 1,130, 1,405,
4,215 and 5,655 on the five rain dates.

**Reading.** A description of eight days. The marker was higher when the
ground was wetter and more rain had fallen over the previous weeks, and
lower when it was warm. It rose just as steadily with the order of the
dates, so a season and a trend over the year cannot be told apart. It
showed no relation to the enterococcus or E. coli counts in the same
samples. The forecast's own pattern runs the other way: failures at the
ocean sampling place are most common when the ground index is low.

## Do E. coli and enterococcus move together, wet against dry (12 December 2026)

Question, raised after looking at the human-marker chart: do the two bacteria counts agree with each other more on wet mornings than on dry ones? Run once by Claude Fable 5.2; not independently recomputed.

Data: the Coalition's creek results as published on Surfrider's site (table `bwtf_lindamar`), four places, 20 January 2025 to 16 November 2026, 94 mornings with both counts. 30 March 2026 left out, as in the other creek checks. Dry means under 1 mm of rain on the day plus the two days before (the forecast's rule). Measure: rank correlation of the two counts; 90% ranges from 1,000 re-draws of mornings.

Result (table: `docs/review/ecoli_enterococcus_agreement_wet_dry.csv`):

- Dry mornings, all four places: 0.47 (0.37 to 0.57), 72 mornings.
- Mornings with 1 mm or more: 0.78 (0.62 to 0.88), 22 mornings.
- Mornings with 10 mm or more: 0.84 (0.60 to 0.92), 10 mornings.
- Wet minus dry: 0.31 (0.11 to 0.45).
- Dry mornings by place: Linda Mar Bridge 0.67, Creek Mouth 0.40, Peralta Bridge 0.34, Adobe Sanchez 0.31.

Reading: the two counts agree closely after rain and only loosely in dry weather, most loosely at Adobe Sanchez and Peralta Bridge. This does not say what the source is in either case.
