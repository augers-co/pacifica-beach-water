# Refit on the current rain record: Part B (everything else that was tried)

Run by Claude Sonnet 5.5, 12 December 2026, in the cloud workspace. Scripts, logs and outputs are in `docs/review/refit/B/`. "Old" = `pooled_reruns_tests.csv` (rain3, ground as fitted earlier); "new" = `refit/pooled_tests.csv`. Every script was run first on the old inputs, then on the new, changing nothing else. `reproduction_check.csv` lists the comparisons with the earlier saved outputs.

## Reproduction (step 1 of the plan)
Reproduced, to the rounding of the saved files: all 29 + 4 + 5 tests of groups A to C (scores to 0.0005, weights and ranges to 0.005, the T1 to R rows exactly), the selection (all six scores, and which of the 50 inputs were picked in each round, exactly), the margin simulations (0.8% of shuffles reach +0.01; typical gain 0.0054, 26% reach +0.01), the tide follow-up (every row), creek 5 to 9 days, rain by day, the groundwater stand-in, the warmth regressions, dry-day exploration, two models, past weather, thresholds, and the same-morning creek counts. Not reproduced: see list (d).

## Flags (pre-set lines crossed or nearly crossed)
1. **A finding stops being one: rain at a gauge on the previous day.** Weight 0.23 (0.00 to 0.48) becomes 0.22 (-0.01 to 0.47); score change +0.003 becomes +0.002. Its range now includes zero (lower end -0.0085). Table C1 loses "A finding." (replacement B06). The gauge series itself was not rebuilt (the raw gauge file is not in the repository), so only the base model and the other tests moved; no positive value in the saved series equals the ERA5 value, so it does not appear to depend on the rain download.
2. **Nothing reaches +0.01.** Largest new changes: height and direction +0.005 (was +0.005), creek mouth 5 to 9 days +0.004 (was +0.002), highest high water +0.003. No input is adopted. No other weight changes side of zero. Close to zero: Mid-outgoing tide state lower end -0.004 (was -0.016), county results 4 to 10 weeks old lower end -0.003 (was -0.007), both still include zero.
3. **Automatic selection.** Hidden-year: two-input 0.709, stepwise 0.681, logistic 0.660 (old 0.708, 0.671, 0.646). Stepwise minus two-input is -0.028 with a 90% range of **-0.056 to +0.001**, which now touches zero (old -0.037, -0.066 to -0.007). Logistic -0.049 (-0.083 to -0.016; old -0.062, -0.097 to -0.026). **Forward in time: two-input 0.684, stepwise 0.697, logistic 0.671 (old 0.683, 0.689, 0.683).** Stepwise now beats the two-input model by 0.013 forward in time (a margin of 0.01 is the bar, but the adoption rule rests on the hidden-year score) and logistic is 0.013 below, so "about the same" no longer fits. Neither is adopted. Never picked: air temperature, wave height, wave power, swell direction (still true). Picks from all the data are unchanged for both methods. Caveat: the 13 gauge-rain candidates (gr_*) are as saved; the 21 other rain-built candidates were rebuilt from `weather_daily` and `rain_context`.
4. **Dry-day set is 330, not 331** (one test, 23 Feb 2026, goes from 0.4 to 3.1 mm); rain days 118, not 117. The "331" also appears in Sections 3.1, B.3, Figure 3's caption and Appendix D (lines 176, 190, 380, 635 of the paper); those belong to Part A and are not in my replacements. Only F.5 is.
5. **The "all lowered the score" line for the past-weather measures on the dry season** (inputs-tried F2) no longer holds exactly: mean temperature over 30 days is +0.0006 there. Not in the paper.

## Old and new side by side (selected rows; the other tests moved by 0.002 or less in score, none changed side of zero; full table in `results_all_inputs.csv`)
| Test | Old change; weight (90%) | New change; weight (90%) |
|---|---|---|
| Highest high water, 24 h (448) | +0.003; -1.22 (-2.10 to -0.35) | +0.003; -1.23 (-2.12 to -0.36) |
| County results 4 to 10 weeks old | +0.002; 0.63 (-0.01 to 1.32) | +0.002; 0.63 (-0.00 to 1.32) |
| Gauge rain, previous day | +0.003; 0.23 (0.00 to 0.48) | +0.002; 0.22 (-0.01 to 0.47) |
| Falling tide at 09:00 | +0.002 (0.46; 0.09 to 0.85) | +0.002 (0.46; 0.10 to 0.84) |
| Groundwater stand-in, added / anomaly | -0.004, -0.50 (-1.08 to 0.07) / -0.003, -0.22 (-0.71 to 0.27) | -0.004, -0.51 (-1.10 to 0.06) / -0.004, -0.23 (-0.73 to 0.26) |
| Creek mouth 5 to 9 days (141) | +0.002; 0.32 (-0.24 to 0.96); Surfrider -0.032 | +0.004; 0.29 (-0.26 to 0.92); Surfrider -0.012 |
| In place of ground: season / Nov-Apr / creek flow | -0.021 / -0.062 / -0.012 | -0.021 / -0.064 / -0.013 |
| Rain on three days separately | -0.003; 0.61, 0.44, 0.31 (score 0.705 v 0.708) | -0.004; weights the same (0.705 v 0.709) |
| Tide height (438) | +0.004; -0.45 (-0.78 to -0.13) | +0.004 (0.0035); -0.45 (-0.79 to -0.12) |
| Height and direction / four states | +0.005 / -0.006 | +0.005 / -0.006 |

(The 0.0035 for tide height rounds to +0.004; it is on the edge.)

**Simulations (C.1).** Shuffled tide height reaches +0.01 in 0.8% of 600 tries (old and new), typically -0.002. Power simulation: median +0.0052 (old 0.0054), reaches +0.01 in 26% (old 26%). Paired changes on 438 tests: height +0.0035 (old 0.0041), highest high water +0.0041 (0.0044), together **+0.0023 (old 0.0029; text says +0.003, becomes +0.002)**, height+direction +0.0048.

**Tide, C.2.** Weight -0.45 (-0.79 to -0.12). By group: county -0.13 (-0.58 to 0.32), Surfrider -0.78 (-1.37 to -0.25), both unchanged; difference -0.72 (-1.44 to -0.06) (old -0.71, -1.42 to -0.04), still excludes zero. Negative in all five years (2022 to 2026: -0.35, -0.29, -1.06, -0.88, -0.04), on dry (-0.35, -0.72 to 0.00; 320) and rain days (-0.87; 118). Quarters unchanged (Surfrider lowest 69% against 57%; highest 56% against 72%). Direction: no effect in either group. The 70% to 57% example: the weight gives 57.7% in both runs, which rounds to 58%; the paper's 57% was already a truncation (not changed by the refit; I did not put it in the replacements).

**Part-of-record tests and shapes.** Dry days (330): ground-only score 0.670 (0.669 on 331); no added measure reaches +0.01 (largest +0.003); one range excludes zero, which group sampled (0.21; 0.01 to 0.42). On the 236 dry for a week: rain over 14 days +0.015, 0.35 (0.10 to 0.65), unchanged lead. Two models: season May to Oct -0.012 (-0.011), Apr to Oct -0.006 (-0.005), by weather -0.004 (-0.002), both inputs each -0.010 (-0.009), rain x ground -0.002 (-0.002); none adopted. Past temperature or sunshine in place of the ground index: best 0.689 (max temperature, 60 days) against 0.709 (0.688 against 0.708).

**Appendix F.** Same-morning creek counts (group D) and the "adds nothing" sentence in F.3: **no change**. The saved pairs table was already built from the current record (identical to the new table on all 114 matching dates), so the published figures are unchanged (creek mouth +0.016, 0.77 (-0.34 to 1.95); five tests all null). Groundwater stand-in: correlation 0.83 (both); on dry days 244 of 330 above normal, 60% failed, 86 below, 60% (old 245 of 331, 60%, 60%); score without 0.709 (0.708), (b) in place 0.696 (0.696), (c) 0.705 (0.704), (d) 0.706 (0.705); weight -0.23 (-0.73 to 0.26) (old -0.22, -0.71 to 0.27). Warmth: ocean 0.006 per degree against normal (-0.027 to 0.036), creek sites unchanged (they use the current record in both runs); the statement stands.

**Also computed, outside the list.** C.3 window and no-log variants (0.695, 0.708, 0.709, 0.685, 0.670; 0.704; index unlogged 0.701 becomes 0.700; the rest unchanged) and the ground weight with season added (-0.95 (-1.74 to -0.28) becomes -0.96 (-1.75 to -0.29); score 0.693 becomes 0.694). These overlap Part A; I included them in replacements (marked) so nothing falls between parts.

Files: `results_all_inputs.csv` (61 rows), `replacements.csv`, `reproduction_check.csv`, `item*_{old,new}.csv`, scripts `item*.py`.

## (d) Not reproduced or not regenerated
1. Volunteer gauge test (0.710 against 0.726) and automated gauge test (0.709 against 0.709, 210 tests): the CoCoRaHS and CDEC records are not in the database or repository. Only the baselines can be redone (county 243: old 0.726, new 0.728; 210 tests: old 0.709, new 0.710). Table C1 row mixes these with the hourly figure; I replaced only the hourly sentence, so the row now sets old gauge figures beside a new hourly one. Recommend a note.
2. Hourly rain reproduced at 0.722 against 0.726, but the highest hourly three-day rain is 91.1 mm here against 96.3 mm recorded earlier, and forward 0.721 against 0.722; `rain_hourly` has probably been refreshed since.
3. Gauge-rain candidates (gr_*) in the selection and the gauge-previous-day test: kept as saved; cannot be rebuilt.
4. Recent results by age and source, several versions (`v0.2-recent-results.md`), and the 2c checks (Surfrider-term, Surfrider-only fits): not rerun; only the pooled versions in A are.
5. The tide-example "57%": does not reproduce as 57 (57.7%); see above.
6. `docs/inputs-tried.md` and its CSV were not edited (read-only brief); `results_all_inputs.csv` has the new values for every row.
7. The rain-by-day test pairs current daily rain with the ground index of each table, in old and new runs alike (as the earlier run did), so its "old" is not purely the earlier download.
