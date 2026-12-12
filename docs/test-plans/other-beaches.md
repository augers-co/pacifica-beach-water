# Do other beaches show Linda Mar's dry-weather pattern?

Written 12 December 2026 by Claude Fable 5.2, before any data for other
beaches was fetched. Part A is run by one Claude Sonnet 5.5 agent and Part B
by another; Claude Fable 5.2 then recomputes Part A's main figures from the
saved tables.

## Questions

1. At other California beaches where a creek or lagoon reaches the sand in
   dry weather, do tests fail more often on dry days as the ground dries, and
   least on the wettest winter ground, as at Linda Mar?
2. Do the beaches that match have creeks running through built-up areas, and
   when were those areas and their sewers built?

## Part A: the data

**Beaches.** Two groups, fixed here.

- *San Mateo County.* Every ocean station the county samples (same agency
  and laboratory arrangements as Linda Mar) with at least 100 enterococcus
  results from 2022 on in the state's database.
- *Named beaches elsewhere,* chosen because a creek, river, lagoon or drain
  reaches them, or because they are known for dry-weather failures: Cowell
  Beach (Santa Cruz); Capitola Beach at Soquel Creek; Rio Del Mar at Aptos
  Creek; Arroyo Burro; East Beach at Mission Creek (Santa Barbara); Santa
  Monica Pier; Topanga; Surfrider Beach at Malibu Lagoon; Doheny State Beach
  at San Juan Creek; Poche Beach; Oceanside at the San Luis Rey River; Clam
  Beach at Strawberry Creek (Humboldt). A beach with under 100 results from
  2022 on, or sampled only from April to October, is reported as such and
  left out of the winter comparison.

**Sources.** Enterococcus results from the state's public database
(data.ca.gov, "Surface Water - Fecal Indicator Bacteria Results"). Daily
rain for each beach's watershed from the same reconstruction the project
uses (ERA5 through Open-Meteo). If that service refuses requests, a second
gridded rain record is used for every beach including Linda Mar, and said.

**The ground index** is computed for each beach exactly as the project
computes it for Linda Mar (`docs/inferences.md`, section 3), from that
beach's rain. Before it is used elsewhere, the agent's code must reproduce
the project's own `rain_context.ground_idx` for Linda Mar from
`weather_daily`.

**Limit.** 104 for a single enterococcus sample at every beach. A dry day
has under 1 mm of rain on the day and the two days before. Highest result
where a station has more than one on a day.

**For each beach, tests from 3 January 2022 on** (and 2015 to 2021 as a
second period):

- tests, share that failed, share of failures that came on dry days;
- on dry days: tests, share failed, and share failed in thirds of that
  beach's ground index from driest to wettest;
- on dry days: the weight on log10 of the ground index in a logistic
  regression, with a 90% range from 2,000 re-draws (seed 20261212);
- on all days: the weights on ln(1 + rain over three days) and on log10 of
  the ground index, with 90% ranges;
- on dry days: share failed May to October and November to April.

**What counts as matching Linda Mar,** set in advance. Both must hold from
2022 on: (a) a dry-weather problem, meaning at least 20% of dry-day tests
failed; and (b) drier ground goes with more failures, meaning the dry-day
weight on the ground index has a 90% range wholly below zero. A beach
meeting (b) with under 20% failing is reported as "same direction, fewer
failures". Linda Mar's own figures, computed by the same code, are the
check on the method: about 60% of dry-day tests failing and a weight near
-1.1.

**Cautions fixed in advance.** Some twenty to forty beaches are examined, so
at a 90% range two to four will meet (b) by chance if nothing is going on.
The ground index was designed for Linda Mar's valley; elsewhere it is only
a measure of how long and how hard it has rained. A match shows the same
pattern in the tests, not the same cause.

## Part B: the places

For every beach in Part A's lists, from published sources with links:

- what water reaches the beach in dry weather (creek, lagoon, river, storm
  drain, none), and whether a sand bar closes it in summer;
- what the creek runs through (houses, farms, parkland, open hills);
- when the built-up area was mostly built, and when its sewers were laid or
  last substantially replaced, with septic systems noted;
- any published investigation of the source of bacteria there (sewer leaks,
  human markers, birds, kelp, encampments).

Each entry says how sure it is and gives its source. Where nothing was
found, it says so. Nothing is filled in from general knowledge without a
source.

## How the two parts are put together

After both are done: the beaches that match are set beside what Part B
found, and the same for those that do not. With so few beaches this can
only show whether the idea holds together, not prove a cause.

## Results

12 December 2026. Part A was run by a Claude Sonnet 5.5 agent; Claude Fable
5.2 recomputed the dry-day shares and weights for every beach from the saved
tests with separate code, and they agree (shares to 0.001, weights to 0.01).
Part B was done by a second Claude Sonnet 5.5 agent; its sources have not
been checked by a second reader. Files are in `docs/review/other-beaches/`:
`part-a-report.md`, `dry_day_pattern_by_beach.csv`,
`tests_with_rain_and_ground.csv`, `beaches_used.csv`,
`recomputed_by_fable.csv`, `part-b-report.md`, `part-b-places.csv`.

### Departures from the plan

- **Rain.** Open-Meteo refused every request (a daily limit on this
  machine's address). As the plan allowed, rain for every beach, Linda Mar
  included, comes from PRISM, a gridded record with cells of about 4 km,
  through NOAA's ACIS service. For Linda Mar's county station the two rain
  records give nearly the same answer: 56% of dry-day tests failing and a
  weight of -1.23 (-1.75 to -0.78) with the project's rain; 57% and -1.42
  (-2.04 to -0.90) with PRISM. How the other beaches would differ under the
  project's rain record is not known.
- **Oceanside.** The station nearest the San Luis Rey River has 14 results
  from 2022 on. The agent added a station 0.4 km away as a stand-in, which
  the plan did not provide for; it had too few failures to assess either way.
- **Clam Beach** has no results after October 2021 and is left out.
- **One station per beach**, the one nearest the creek or drain, chosen
  before results were seen. The station taken for Surfrider Beach at Malibu
  Lagoon was identified from its position and code, not from a source.
- **The county's list of sites** could not be read from its website; the
  list was built from the state's database.

### Checks

Both passed. The agent's code reproduces the project's ground index for
Linda Mar exactly, and Linda Mar's own figures as above.

### Part A: 30 stations, tests from 3 January 2022

Dry-day tests only. The weight is on log10 of the ground index: negative
means more failures on drier ground.

| Beach | Dry-day tests | Failed | Driest / middle / wettest third | Weight (90% range) | By the plan's rule |
|---|---|---|---|---|---|
| Linda Mar, county station 5 | 166 | 57% | 77% / 60% / 35% | -1.42 (-2.04 to -0.90) | Matches |
| Pillar Point Harbor, station 9 | 159 | 32% | 40% / 34% / 23% | -0.82 (-1.46 to -0.26) | Matches |
| Montara and Moss Beach (Fitzgerald) | 140 | 22% | 21% / 28% / 17% | -0.56 (-1.31 to 0.08) | Does not match |
| Santa Monica Pier | 956 | 43% | 43% / 41% / 45% | -0.01 (-0.17 to 0.15) | Does not match |
| Pillar Point Harbor, station 5 | 159 | 30% | 13% / 42% / 34% | 0.75 (0.16 to 1.33) | Does not match; opposite direction |
| Topanga Beach | 917 | 21% | 13% / 23% / 28% | 0.55 (0.35 to 0.76) | Does not match; opposite direction |
| Pillar Point Harbor, station 7 | 157 | 17% | 15% / 21% / 13% | -0.07 (-0.80 to 0.66) | Does not match |
| East Beach at Mission Creek | 230 | 14% | 4% / 7% / 32% | 1.74 (1.15 to 2.60) | Does not match; opposite direction |
| Surfrider Beach at Malibu Lagoon | 930 | 14% | 4% / 7% / 30% | 1.71 (1.39 to 2.12) | Does not match; opposite direction |
| Capitola Beach at Soquel Creek | 179 | 13% | 12% / 14% / 15% | -0.02 (-0.58 to 0.53) | Does not match |
| Doheny State Beach at San Juan Creek | 209 | 10% | 4% / 9% / 16% | 0.75 (0.14 to 1.51) | Does not match; opposite direction |
| Gazos Creek | 177 | 10% | 7% / 12% / 12% | 0.27 (-0.32 to 0.88) | Does not match |
| Venice Beach (Half Moon Bay) | 126 | 9% | 0% / 7% / 19% | 2.68 (1.72 to 4.28) | Does not match; opposite direction |
| Arroyo Burro | 216 | 6% | 10% / 0% / 10% | 0.23 (-0.60 to 1.15) | Does not match |
| Poche Beach | 197 | 5% | 9% / 2% / 5% | -0.53 (-1.51 to 0.38) | Does not match |
| Cowell Beach | 228 | 4% | 5% / 7% / 1% | -0.21 (-1.04 to 0.67) | Does not match |

Too few dry-day failures to assess (0% to 6% of dry-day tests failing):
Linda Mar station 7, Rockaway, Sharp Park, Pillar Point Harbor station 8,
Surfers Beach, Dunes, Roosevelt, Francis, San Gregorio, Pomponio, Pescadero,
Bean Hollow, Rio Del Mar, and the Oceanside stand-in.

Dry days in the dry season (May to October) against dry days in the rainy
season (November to April), share failing: Linda Mar station 5, 65% against
43%. Every other beach with enough failures to compare was about level or
higher in the rainy season: Santa Monica Pier 40% against 46%; Pillar Point
Harbor station 9, 35% against 27%; Topanga 18% against 26%; Malibu Lagoon 8%
against 23%; East Beach 8% against 23%; Venice Beach 3% against 19%.

2015 to 2021: no beach meets both conditions, Linda Mar included (28% of its
dry-day tests failed, and its weight's range includes zero). Pillar Point
Harbor station 9 had a weight of the opposite sign in that period.

### Reading, by the rule set in advance

- Linda Mar's pattern is not common. Of 16 stations with enough dry-day
  failures to assess, one besides Linda Mar meets both conditions, Pillar
  Point Harbor station 9, and with 15 regressions one or two would meet the
  second condition by chance. Its weight had the opposite sign in the
  earlier period. Montara and Moss Beach leans the same way and falls short.
- Six beaches go the other way, with more dry-day failures on wetter ground,
  several of them where a creek or lagoon reaches the sand.
- Santa Monica Pier fails on dry days about as often as Linda Mar, with no
  relation to the ground index at all.
- Most of San Mateo County's ocean stations, including those at creek mouths
  on the rural south coast, almost never fail on dry days.

### Part B set beside Part A

With one clear match there is no group of matching beaches to compare, so
the second question cannot be answered by comparison. What can be said:

- A creek through a built-up area does not by itself produce the pattern.
  Arroyo Burro, Mission Creek, Soquel Creek and Calera Creek at Rockaway run
  through built-up areas, by Part B's sources, and their beaches do not show
  it.
- Dates for when sewers were built or replaced were not found for nearly
  every place, so sewer age cannot be compared.
- Many of the other creek-mouth beaches have a sand bar or lagoon that
  closes in summer, and published investigations there point to birds as
  often as to sewers. No source was found on whether San Pedro Creek's mouth
  closes.
- Part B found published investigations at Linda Mar pointing to human
  sources (a 2006 source-tracking study quoted in a 2012 Regional Board
  report, and a May 2026 report of the watershed coalition with a human
  genetic marker highest at the creek mouth and also high at Peralta Bridge
  and Sanchez Adobe). These were read by the agent only.

### Limits

PRISM rain in place of the project's rain record; a ground index designed
for one valley applied to other climates; one station per beach; beaches in
the same town share a rain cell; Santa Monica Pier's failures rose steeply
across the period, so its figures mix a trend with everything else.
