# Part A: do other California beaches show Linda Mar's dry-weather pattern?

Run on 12 December 2026 by a Claude Sonnet 5.5 agent, following Part A of `other-beaches.md`. Every number below was produced by code; the tables are in the CSV files listed at the end.

## What was done

1. Enterococcus results were taken from the state's public database (data.ca.gov, "Surface Water - Fecal Indicator Bacteria Results", both the 2010-2020 and 2020-to-present tables) through its query service, for the chosen stations.
2. Results are treated as the project treats Linda Mar's: units MPN or CFU per 100 mL, results marked "less than" or "greater than" used at their printed value, and when a station has more than one result on a day the highest is kept. Results with no value or a placeholder value of zero or below (31 rows over all stations, none at Linda Mar #5) were dropped, and so were 340 results in "copies per 100 mL" (a different kind of test, at three Oceanside-area stations). A test fails when the result is over 104.
3. Daily rain for each beach's watershed was turned into the flow index and ground index with the project's two formulas (flow: 0.90 of yesterday plus half of today's and half of yesterday's rain; ground: 0.97 of yesterday plus 0.10 of yesterday's flow). Rain over three days is rain on the test day plus the two days before. The ground index used for a test is the value dated on the test day, which is built from rain through the day before. The ground index is floored at 1 before taking log10.
4. A dry day has under 1 mm of rain over those three days combined (I read the plan's "on the day and the two days before" as the three-day total, the same quantity used for the rain weight). Two periods: tests from 3 January 2022 on (last test 19 to 28 October 2026 depending on the beach) and tests from 1 January 2015 to 31 December 2021.
5. Logistic regression is the ordinary unpenalised kind, fitted by Newton's method. The 90% ranges are the 5th and 95th percentiles of 2,000 re-draws of the tests with replacement (seed 20261212, one fresh generator per beach and period; the same re-drawn tests feed the dry-day and all-day fits). A re-draw whose fit did not settle was skipped: at most 4 of 2,000 for the dry-day fits and 15 of 2,000 for the all-day fits at any beach. Thirds are cut on each beach's own dry-day ground index (driest third has the lowest values; ties at a cut point go to the lower third, so thirds can be slightly unequal). A regression was not run where a beach had fewer than 10 failures or fewer than 10 passes among its dry-day tests (all-day regression: among all tests).

## The rain source actually used (a departure from the plan)

The plan says to use the project's rain source (ERA5 through Open-Meteo), and if that refuses, a second gridded rain record for every beach including Linda Mar. Open-Meteo refused every request: HTTP 429 with the message "Daily API request limit exceeded. Please try again tomorrow", and a wait time of about 7 hours. I tried three times over several minutes, with plain requests and an unchanged identity, then stopped. I used the **PRISM gridded daily rain (about 4 km cells) from NOAA's Regional Climate Centers service (ACIS, `data.rcc-acis.org/GridData`, grid 21)** for all 30 beaches, Linda Mar included, for 1 January 2013 to 31 October 2026. No day was missing.

Consequences, stated once:
- Every number in the tables below uses PRISM rain, so absolute values differ somewhat from ones that ERA5 would give. The only direct comparison available is Linda Mar, shown in the second check. ERA5 for the other beaches could not be fetched, so how much the other beaches' results would shift is unknown.
- PRISM cells are about 4 km wide and each cell has one elevation. Several beaches fall in the same cell (for example Dunes, Roosevelt and Surfers Beaches and Pillar Point Harbor #9), and the cell centre can sit well above the beach (Linda Mar's cell, at the project's own watershed point, is at 719 m). Cells and elevations are recorded in `beaches_used.csv`.
- I believe PRISM's rain day ends at about 4 a.m. Pacific time, not midnight, so a morning sample's own-day rain is attached a little differently than with ERA5. I did not test this.

## Check 1: reproducing the project's ground index

My own code for the two formulas was run on the project's `weather_daily` rain (Open-Meteo ERA5 for Pacifica, 1998 to 7 December 2026) and compared with `rain_context`.
- Started from the first day in the table (1 January 1998): the flow index and the ground index agree with the project's to the last digit, maximum difference 0.0 over all 10,568 days.
- Started from 1 January 2013, as the beach series here are: after one year the largest difference is 0.0031 ; from 1 January 2015, when the two periods begin, it is 0.00000005.
- On the 243 test days of the project's own record, my ground index equals the project's `ground_idx` exactly (maximum difference 0.0).

Result: passed. The main run went ahead.

## Check 2: reproducing Linda Mar's own figures

Linda Mar Beach #5 only, 243 tests from 3 January 2022 to 19 October 2026 (the same 243 as the project's frozen record; results identical). The plan's figures (about 60% of dry-day tests failing, weight near -1.1) are for county and Surfrider tests pooled; this is the county station alone.

| Rain source | Dry-day tests | Dry-day failed | Weight on log10 ground index, dry days (90% range) | Failed in thirds, driest / middle / wettest |
|---|---|---|---|---|
| Project's own rain (Open-Meteo ERA5) | 177 | 56% (99) | -1.23 (-1.75 to -0.78) | 78% / 53% / 37% |
| PRISM, used for everything below | 166 | 57% (95) | -1.42 (-2.04 to -0.90) | 77% / 60% / 35% |

Other figures for the 243 tests: 62% fail in all; with the project's rain, the all-day weights are 0.80 on ln(1 + rain over three days) and -1.39 on log10 ground index, against the project's frozen 0.77 and -1.36 (the frozen file was fixed when the rain data were slightly different: its three-day rain differs from today's by up to 3.3 mm and its ground index by up to 0.37 on single days, so exact equality was not expected).

Result: passed in the sense that both rain sources give a dry-day failure rate of 56-57% (plan: about 60%) and a dry-day weight that is negative with a range wholly below zero (-1.2 and -1.4; plan: near -1.1). The figures are close but not identical to the plan's, and PRISM gives a somewhat stronger weight than ERA5 at Linda Mar. Both Linda Mar classifications are "matches". In the earlier period (2015-2021), Linda Mar does **not** show the pattern with either rain source: 28% (PRISM) or 30% (ERA5) of dry-day tests failed, and the weight was small with a range that includes zero (-0.24, -0.69 to 0.17 with PRISM).

## Which beaches were used

30 stations were analysed: 19 San Mateo County ocean stations and 11 named beaches elsewhere. `beaches_used.csv` has one row for every station considered, with counts, months sampled, rain coordinates and the reason for each inclusion or exclusion.

San Mateo County: every station of the county's BeachWatch programme on the Pacific coast (Pillar Point Harbor's four stations are included as ocean-side) with at least 100 results from 2022 on. Left out: eight San Francisco Bay stations (Aquatic Park, Coyote Point, Erckenbrack Park, Gull Park, Kiteboard Beach, Lakeshore Park, Marlin Park, Oyster Point Marina) because they are not ocean stations; Montara State Beach and Sharp Park Beach #6, which stopped before 2022; and ten creek or lagoon sampling points with under 6 results each. Linda Mar Beach #7 is about 99 m from #5 (by the state's coordinates) and began in July 2021, so it is not an independent beach and has only 23 results before 2022. The county's stations at one town share rain cells, so beaches within Pacifica or within Half Moon Bay are not independent either.

Named beaches: one station per beach, chosen before looking at results as the station nearest the creek, lagoon or drain mouth with a long record. Cowell Beach: O490. Capitola: O240. Rio Del Mar: O110. Arroyo Burro: WP0000147. East Beach at Mission Creek: WP0000085. Santa Monica Pier: SMB-3-3. Topanga: SMB-1-18 (a regional board document names it Topanga Beach). Surfrider Beach at Malibu Lagoon: SMB-MC-2 (my identification, from its position at the lagoon mouth and the "MC" in the code; I could not find a source that names it). Doheny: S-0. Poche: S-15. Clam Beach and Oceanside are described below.

- **Clam Beach (Humboldt): left out.** Its only station (Clam Beach County Park) has no results after 26 October 2021 (0 from 2022 on) and was sampled in months April to October.
- **Oceanside at the San Luis Rey River: a documented departure from the plan.** The station nearest the river mouth, OC-110, has only 14 results from 2022 on, so under the plan's rule it is left out. I added the next station south, OC-100 (Harbor Beach, about 0.4 km away, 234 results), and report it labelled as a stand-in. It is not the plan's beach as specified, and the Oceanside station list in the plan should be reviewed by its author.
- Mixed units: Cowell Beach, Santa Monica Pier, Topanga, Surfrider, Doheny and Poche report some or all results in CFU (membrane filter) rather than MPN; the same limit of 104 was applied.

## Main table, tests from 3 January 2022 on

"Failed" is the share of all tests over 104. Dry-day failures are in brackets after the share. All figures use PRISM rain.

| Beach | Tests | Failed | Dry-day tests | Dry-day failed | Failed in thirds of ground wetness (driest / middle / wettest) | Weight on log10 ground index, dry days (90% range) | Result |
|---|---|---|---|---|---|---|---|
| Linda Mar Beach #5 (Pacifica) | 243 | 62% | 166 | 57% (95) | 77% / 60% / 35% | -1.42 (-2.04 to -0.90) | matches Linda Mar |
| Linda Mar Beach #7 (Pacifica) | 242 | 11% | 165 | 4% (6) | 0% / 4% / 7% | not run | regression not run (under 10 failures or passes on dry days) |
| Sharp Park Beach #3 (Pacifica) | 225 | 1% | 160 | 0% (0) | 0% / 0% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| Rockaway Beach (Pacifica) | 233 | 6% | 166 | 5% (9) | 11% / 4% / 2% | not run | regression not run (under 10 failures or passes on dry days) |
| Montara/Moss Beach Fitzgerald | 201 | 28% | 140 | 22% (31) | 21% / 28% / 17% | -0.56 (-1.31 to 0.08) | does not match |
| Pillar Point Harbor #5 | 239 | 38% | 159 | 30% (47) | 13% / 42% / 34% | 0.75 (0.16 to 1.33) | does not match |
| Pillar Point Harbor #7 | 234 | 23% | 157 | 17% (26) | 15% / 21% / 13% | -0.07 (-0.80 to 0.66) | does not match |
| Pillar Point Harbor #8 | 236 | 10% | 158 | 6% (9) | 2% / 10% / 6% | not run | regression not run (under 10 failures or passes on dry days) |
| Pillar Point Harbor #9 | 237 | 41% | 159 | 32% (51) | 40% / 34% / 23% | -0.82 (-1.46 to -0.26) | matches Linda Mar |
| Surfers Beach (Half Moon Bay) | 227 | 4% | 153 | 2% (3) | 4% / 2% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| Dunes State Beach (Half Moon Bay) | 234 | 6% | 157 | 3% (5) | 0% / 2% / 8% | not run | regression not run (under 10 failures or passes on dry days) |
| Venice Beach (Half Moon Bay) | 188 | 15% | 126 | 9% (11) | 0% / 7% / 19% | 2.68 (1.72 to 4.28) | does not match |
| Francis State Beach (Half Moon Bay) | 240 | 3% | 161 | 1% (1) | 0% / 2% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| Roosevelt State Beach (Half Moon Bay) | 236 | 8% | 157 | 3% (5) | 0% / 2% / 8% | not run | regression not run (under 10 failures or passes on dry days) |
| Pomponio State Beach | 238 | 5% | 163 | 4% (6) | 0% / 2% / 9% | not run | regression not run (under 10 failures or passes on dry days) |
| Pescadero State Beach | 236 | 3% | 165 | 1% (1) | 0% / 2% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| San Gregorio State Beach | 236 | 8% | 160 | 6% (9) | 4% / 4% / 9% | not run | regression not run (under 10 failures or passes on dry days) |
| Bean Hollow State Beach | 231 | 2% | 169 | 1% (2) | 0% / 2% / 2% | not run | regression not run (under 10 failures or passes on dry days) |
| Gazos Creek Access | 236 | 9% | 177 | 10% (18) | 7% / 12% / 12% | 0.27 (-0.32 to 0.88) | does not match |
| Cowell Beach (Santa Cruz) | 283 | 8% | 228 | 4% (10) | 5% / 7% / 1% | -0.21 (-1.04 to 0.67) | does not match |
| Capitola Beach at Soquel Creek | 223 | 17% | 179 | 13% (24) | 12% / 14% / 15% | -0.02 (-0.58 to 0.53) | does not match |
| Rio Del Mar at Aptos Creek | 120 | 3% | 98 | 3% (3) | 0% / 0% / 9% | not run | regression not run (under 10 failures or passes on dry days) |
| Arroyo Burro Beach (Santa Barbara) | 243 | 9% | 216 | 6% (14) | 10% / 0% / 10% | 0.23 (-0.60 to 1.15) | does not match |
| East Beach at Mission Creek (Santa Barbara) | 269 | 17% | 230 | 14% (33) | 4% / 7% / 32% | 1.74 (1.15 to 2.60) | does not match |
| Santa Monica Pier | 1114 | 46% | 956 | 43% (409) | 43% / 41% / 45% | -0.01 (-0.17 to 0.15) | does not match |
| Topanga Beach | 1101 | 25% | 917 | 21% (196) | 13% / 23% / 28% | 0.55 (0.35 to 0.76) | does not match |
| Surfrider Beach at Malibu Lagoon | 1101 | 20% | 930 | 14% (129) | 4% / 7% / 30% | 1.71 (1.39 to 2.12) | does not match |
| Doheny State Beach at San Juan Creek | 261 | 18% | 209 | 10% (20) | 4% / 9% / 16% | 0.75 (0.14 to 1.51) | does not match |
| Poche Beach (San Clemente) | 219 | 7% | 197 | 5% (10) | 9% / 2% / 5% | -0.53 (-1.51 to 0.38) | does not match |
| Oceanside OC-100 Harbor Beach (substitute for OC-110) | 214 | 7% | 196 | 5% (9) | 5% / 5% / 5% | not run | regression not run (under 10 failures or passes on dry days) |

Weights are on log10 of the ground index (floored at 1); a negative weight means drier ground goes with more failures.

### Same period, all days, and the seasons on dry days

(Regressions run only where a beach had at least 10 failures and 10 passes in all tests.)

| Beach | Weight on ln(1 + rain over three days) (90% range) | Weight on log10 ground index, all days (90% range) | Share of failures on dry days | Dry-day failed May-Oct | Dry-day failed Nov-Apr |
|---|---|---|---|---|---|
| Linda Mar Beach #5 (Pacifica) | 0.52 (0.32 to 0.77) | -1.32 (-1.85 to -0.86) | 63% | 65% (106) | 43% (60) |
| Linda Mar Beach #7 (Pacifica) | 0.79 (0.54 to 1.10) | 0.84 (0.10 to 1.70) | 22% | 3% (105) | 5% (60) |
| Rockaway Beach (Pacifica) | 0.16 (-0.43 to 0.57) | -1.58 (-2.78 to -0.74) | 60% | 6% (108) | 3% (58) |
| Montara/Moss Beach Fitzgerald | 0.47 (0.26 to 0.71) | -0.43 (-1.00 to 0.10) | 54% | 24% (90) | 18% (50) |
| Pillar Point Harbor #5 | 0.44 (0.23 to 0.66) | 0.17 (-0.31 to 0.65) | 52% | 26% (98) | 36% (61) |
| Pillar Point Harbor #7 | 0.67 (0.46 to 0.92) | -0.20 (-0.82 to 0.37) | 49% | 17% (96) | 16% (61) |
| Pillar Point Harbor #8 | 0.59 (0.31 to 0.90) | 0.54 (-0.22 to 1.31) | 39% | 6% (98) | 5% (60) |
| Pillar Point Harbor #9 | 0.63 (0.44 to 0.85) | -1.14 (-1.70 to -0.62) | 53% | 35% (100) | 27% (59) |
| Surfers Beach (Half Moon Bay) | 0.88 (0.51 to 1.41) | -0.15 (-1.28 to 1.13) | 30% | 3% (95) | 0% (58) |
| Dunes State Beach (Half Moon Bay) | 0.69 (0.33 to 1.14) | 1.36 (0.21 to 2.99) | 36% | 1% (99) | 7% (58) |
| Venice Beach (Half Moon Bay) | 0.54 (0.28 to 0.85) | 1.36 (0.57 to 2.23) | 38% | 3% (78) | 19% (48) |
| Roosevelt State Beach (Half Moon Bay) | 0.83 (0.54 to 1.25) | 1.20 (-0.03 to 2.82) | 25% | 2% (98) | 5% (59) |
| Pomponio State Beach | 0.30 (-0.16 to 0.71) | 0.99 (0.10 to 1.93) | 50% | 2% (105) | 7% (58) |
| San Gregorio State Beach | 0.34 (0.01 to 0.64) | 0.30 (-0.44 to 1.07) | 45% | 5% (104) | 7% (56) |
| Gazos Creek Access | 0.01 (-0.50 to 0.31) | 0.08 (-0.43 to 0.61) | 82% | 10% (119) | 10% (58) |
| Cowell Beach (Santa Cruz) | 1.01 (0.73 to 1.37) | -0.59 (-1.25 to 0.08) | 42% | 4% (162) | 5% (66) |
| Capitola Beach at Soquel Creek | 0.46 (0.21 to 0.69) | -0.11 (-0.58 to 0.37) | 62% | 15% (130) | 8% (49) |
| Arroyo Burro Beach (Santa Barbara) | 0.70 (0.36 to 1.20) | 0.42 (-0.29 to 1.30) | 64% | 3% (131) | 12% (85) |
| East Beach at Mission Creek (Santa Barbara) | 0.56 (0.28 to 0.81) | 1.63 (1.09 to 2.37) | 70% | 8% (135) | 23% (95) |
| Santa Monica Pier | 0.39 (0.28 to 0.51) | -0.07 (-0.22 to 0.08) | 80% | 40% (550) | 46% (406) |
| Topanga Beach | 0.40 (0.31 to 0.49) | 0.48 (0.31 to 0.67) | 72% | 18% (537) | 26% (380) |
| Surfrider Beach at Malibu Lagoon | 0.60 (0.49 to 0.71) | 1.33 (1.06 to 1.65) | 60% | 8% (548) | 23% (382) |
| Doheny State Beach at San Juan Creek | 0.94 (0.68 to 1.27) | 0.79 (0.30 to 1.36) | 43% | 9% (116) | 10% (93) |
| Poche Beach (San Clemente) | 1.22 (0.83 to 1.80) | -0.97 (-1.96 to -0.15) | 67% | 7% (117) | 2% (80) |
| Oceanside OC-100 Harbor Beach (substitute for OC-110) | 1.11 (0.76 to 1.58) | -0.06 (-0.93 to 0.92) | 60% | 5% (144) | 4% (52) |

## Which beaches match, by the plan's rule (tests from 2022 on)

The rule: at least 20% of dry-day tests failed, **and** the dry-day weight on the ground index has a 90% range wholly below zero.

- **Matches:** Linda Mar Beach #5 (the reference beach itself) and **Pillar Point Harbor station #9** (Half Moon Bay's harbour; 32% of 159 dry-day tests failed; weight -0.82, 90% range -1.46 to -0.26).
- **Same direction, fewer failures** (range wholly below zero, under 20% failing): none.
- **Do not match** (the regression was run): 14 stations. Of these, 6 had a weight with a range wholly **above** zero, meaning failures were commoner on wetter ground: Pillar Point Harbor #5, Venice Beach, East Beach at Mission Creek, Topanga Beach, Surfrider Beach at Malibu Lagoon, and Doheny State Beach at San Juan Creek. Four of the 14 had at least 20% of dry-day tests failing without a range wholly below zero: Montara/Moss Beach (Fitzgerald Marine Reserve; weight -0.56, range -1.31 to 0.08, just across zero), Pillar Point Harbor #5 and Topanga Beach (both with positive weights, above), and Santa Monica Pier (weight -0.01, range -0.17 to 0.15).
- **Regression not run:** 14 stations with under 10 failures (or under 10 passes) among their dry-day tests: Linda Mar #7, Sharp Park #3, Rockaway Beach, Pillar Point Harbor #8, Surfers Beach, Dunes State Beach, Francis State Beach, Roosevelt State Beach, Pomponio, Pescadero, San Gregorio, Bean Hollow, Rio Del Mar, and the Oceanside stand-in. Their dry-day failure rates are all under 6% (counts are in the main table).
- Excluded before analysis: Clam Beach (Humboldt) and Oceanside OC-110.

## Earlier period, 1 January 2015 to 31 December 2021

For reference; the match rule was fixed for 2022 on only.

| Beach | Tests | Failed | Dry-day tests | Dry-day failed | Failed in thirds of ground wetness (driest / middle / wettest) | Weight on log10 ground index, dry days (90% range) | Result |
|---|---|---|---|---|---|---|---|
| Linda Mar Beach #5 (Pacifica) | 330 | 38% | 229 | 28% (63) | 35% / 21% / 26% | -0.24 (-0.69 to 0.17) | does not match |
| Linda Mar Beach #7 (Pacifica) | 23 | 4% | 18 | 0% (0) | 0% / 0% / 0% | not run | not assessed (too few tests: 23) |
| Sharp Park Beach #3 (Pacifica) | 203 | 3% | 147 | 1% (1) | 2% / 0% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| Rockaway Beach (Pacifica) | 327 | 6% | 239 | 4% (10) | 10% / 3% / 0% | -2.12 (-4.85 to -1.01) | same direction, fewer failures |
| Montara/Moss Beach Fitzgerald | 280 | 24% | 198 | 18% (35) | 12% / 24% / 17% | 0.18 (-0.26 to 0.63) | does not match |
| Pillar Point Harbor #5 | 333 | 33% | 227 | 25% (56) | 14% / 33% / 26% | 0.44 (0.03 to 0.86) | does not match |
| Pillar Point Harbor #7 | 333 | 27% | 227 | 18% (41) | 14% / 23% / 17% | 0.37 (-0.10 to 0.85) | does not match |
| Pillar Point Harbor #8 | 330 | 19% | 226 | 13% (30) | 11% / 15% / 15% | 0.35 (-0.18 to 0.89) | does not match |
| Pillar Point Harbor #9 | 332 | 32% | 225 | 25% (56) | 17% / 28% / 29% | 0.48 (0.05 to 0.89) | does not match |
| Surfers Beach (Half Moon Bay) | 314 | 14% | 223 | 9% (21) | 4% / 11% / 14% | 0.59 (-0.04 to 1.29) | does not match |
| Dunes State Beach (Half Moon Bay) | 322 | 18% | 221 | 13% (28) | 9% / 16% / 12% | 0.06 (-0.45 to 0.55) | does not match |
| Venice Beach (Half Moon Bay) | 308 | 22% | 213 | 15% (33) | 11% / 20% / 15% | 0.25 (-0.24 to 0.71) | does not match |
| Francis State Beach (Half Moon Bay) | 330 | 15% | 226 | 15% (35) | 14% / 20% / 12% | -0.21 (-0.69 to 0.25) | does not match |
| Roosevelt State Beach (Half Moon Bay) | 325 | 18% | 221 | 13% (28) | 14% / 16% / 8% | -0.17 (-0.70 to 0.33) | does not match |
| Pomponio State Beach | 321 | 4% | 231 | 1% (3) | 1% / 0% / 3% | not run | regression not run (under 10 failures or passes on dry days) |
| Pescadero State Beach | 318 | 3% | 237 | 0% (1) | 0% / 1% / 0% | not run | regression not run (under 10 failures or passes on dry days) |
| San Gregorio State Beach | 186 | 4% | 133 | 1% (1) | 0% / 0% / 2% | not run | regression not run (under 10 failures or passes on dry days) |
| Bean Hollow State Beach | 319 | 1% | 237 | 0% (1) | 0% / 0% / 1% | not run | regression not run (under 10 failures or passes on dry days) |
| Gazos Creek Access | 321 | 5% | 237 | 5% (11) | 4% / 5% / 5% | 0.02 (-0.73 to 0.83) | does not match |
| Cowell Beach (Santa Cruz) | 515 | 12% | 395 | 10% (40) | 14% / 10% / 6% | -0.46 (-0.84 to -0.08) | same direction, fewer failures |
| Capitola Beach at Soquel Creek | 392 | 24% | 292 | 18% (52) | 12% / 19% / 23% | 0.20 (-0.15 to 0.58) | does not match |
| Rio Del Mar at Aptos Creek | 321 | 7% | 236 | 1% (3) | 1% / 0% / 3% | not run | regression not run (under 10 failures or passes on dry days) |
| Arroyo Burro Beach (Santa Barbara) | 372 | 12% | 295 | 7% (21) | 5% / 4% / 12% | 0.36 (-0.27 to 1.09) | does not match |
| East Beach at Mission Creek (Santa Barbara) | 394 | 20% | 303 | 11% (34) | 10% / 6% / 18% | 0.49 (-0.05 to 1.10) | does not match |
| Santa Monica Pier | 1789 | 14% | 1546 | 11% (170) | 12% / 11% / 10% | -0.25 (-0.45 to -0.04) | same direction, fewer failures |
| Topanga Beach | 1782 | 17% | 1495 | 14% (202) | 6% / 9% / 26% | 1.09 (0.86 to 1.35) | does not match |
| Surfrider Beach at Malibu Lagoon | 1778 | 14% | 1516 | 9% (140) | 3% / 5% / 20% | 1.28 (0.99 to 1.58) | does not match |
| Doheny State Beach at San Juan Creek | 422 | 11% | 346 | 3% (11) | 0% / 0% / 10% | 3.81 (2.62 to 5.86) | does not match |
| Poche Beach (San Clemente) | 344 | 4% | 294 | 2% (7) | 3% / 0% / 4% | not run | regression not run (under 10 failures or passes on dry days) |
| Oceanside OC-100 Harbor Beach (substitute for OC-110) | 453 | 6% | 409 | 4% (15) | 1% / 1% / 9% | 2.35 (1.37 to 3.78) | does not match |

In this period no beach, Linda Mar #5 included, has both 20% dry-day failures and a range wholly below zero. Three have a range wholly below zero with fewer failures: Rockaway Beach, Cowell Beach and Santa Monica Pier. **Pillar Point Harbor #9, which matches from 2022 on, had the opposite sign in 2015-2021** (weight 0.48, range 0.05 to 0.90): failures were commoner on wetter ground. Linda Mar itself did not match in 2015-2021 either.

## Limits

- **Many beaches, one rule.** 29 beaches other than Linda Mar #5 were examined for 2022 on and regressions were run for 15 of them. If nothing were going on, a few weights could still fall wholly below zero by chance at a 90% range, so one match among them (Pillar Point #9) is about what chance could produce; it also reversed sign in the earlier period. This is a single beach among related ones.
- **Not independent.** Linda Mar #5 and #7, the four Pillar Point stations, and the stations within Pacifica and within Half Moon Bay share rain cells and nearby water. The four Pillar Point stations disagree sharply (rates from 6% to 32% on dry days), which shows how much station position matters.
- **The ground index is Linda Mar's.** Its constants were chosen for San Pedro Creek's valley and are used unchanged. Elsewhere it measures only how long and how hard it has rained. A match shows the same pattern in the tests, not the same cause.
- **Trends.** Where failures rose over the years (for example Santa Monica Pier's share of tests failing rose from 9% in 2016 to 57% in 2025, from the saved tests), a pattern could come from the trend, not the ground. The weights were not adjusted for year. Santa Monica Pier's high 2022-on rate (43% on dry days) comes from that rise.
- **Rain.** PRISM, not the project's ERA5; coarse cells; the watershed point for each creek is my approximate choice (coordinates in `beaches_used.csv`; only Linda Mar's is the project's).
- **Station choice.** One station per beach; a different station at the same beach (for example, Capitola's other station, East Beach's other station) could give different figures. The Surfrider and Oceanside station identifications are uncertain, as said above.
- **Dry-day definition.** Total of three days under 1 mm. A stricter reading (each day under 1 mm) was not run.
- **Daily maximum.** At the Los Angeles County stations with about one result a day, the test count is large, so their 90% ranges are narrow.

## Files

- `/mnt/user-data/outputs/other-beaches/beaches_used.csv`
- `/mnt/user-data/outputs/other-beaches/dry_day_pattern_by_beach.csv` (includes the two Linda Mar rows with the project's own rain, marked in the rain_source column, and one row each for the excluded named beaches)
- `/mnt/user-data/outputs/other-beaches/tests_with_rain_and_ground.csv` (24,230 rows; columns include the dry-day flag, the ground index and the floored ground index)
- `/mnt/user-data/outputs/other-beaches/part-a-report.md`
- Code and downloaded data (scratch): `/root/claude-science-work/claude-042486f3/.cache/other_beaches/` (`ob.py` analysis functions, `cfg.py` beaches and rain points, raw state data in `raw_enterococcus.pkl`, rain files `acis_*.json`).
