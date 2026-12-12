# The December 2026 rebuild: one rain record, every figure regenerated

**What was wrong.** The table the model was first fitted to (`docs/review/pooled_reruns_tests.csv`) mixed two downloads of the rain record. Its 243 county rows carried three-day rain and a ground index from an earlier download (the one behind the November pass-mark work); its 205 Surfrider rows matched the database. On 28 county rows the three-day rain differed from the current record, by up to 3.3 mm. Why the two downloads differ is not traced. Found on 12 December 2026 when a planned check stopped at its reproduction step (`docs/review/post-review/REPORT.md`).

**What was done.** Plan: `docs/test-plans/refit-on-current-record.md`, written first. The table was rebuilt from the database as it stood (rain record through 7 December 2026). Its county rows are `pooled_tests_county_rows.csv` here; Surfrider's rows are not redistributed, and `REPLICATE.md` says how to rebuild the whole table from Surfrider's own download. Three runs by Claude Sonnet 5.5 each reproduced the paper's earlier figures from the earlier inputs, then regenerated them from the rebuilt table:

- `A/` the model and its main tables. `A/side_by_side.csv` lists 275 quantities, old and new. `A/pooled_model.py` (also at `pipeline/pooled_model.py`) builds the table from the database, fits and scores the model; it is not used by the live forecast.
- `B/` every other input tried, the automatic selection, the simulations and the tide results. `B/REPORT.md`, `B/results_all_inputs.csv`.
- `C/` the published pass mark, full and eased, on a rebuilt table of candidate inputs. `C/REPORT.md`.

Claude Fable 5.2 recomputed with separate code: the weights, the cross-validated and forward-in-time scores, the yearly and dry/wet scores, the four levels, and the eased pass mark for the two-input equation. All agree; random divisions with different seeds gave 19 passes in 60 against 23.

**What changed.**

- Weights 2.055, 0.617, -1.227 became 2.066, 0.628, -1.239. Cross-validated ranking score 0.708 became 0.709 (far over 0.757 to 0.758); forward in time 0.683 to 0.684.
- Five of 448 tests changed level. Levels: 118/122/153/55 tests; 42%, 59%, 78%, 87% failed.
- Dry-day tests (under 1 mm in three days): 331 became 330.
- No conclusion changed. Nothing reached the 0.01 margin; no model met the full pass mark; the eased pass mark stayed mixed (pass with 2026 kept back, fail with 2025-26, 23 of 60 random divisions).
- Two results crossed a line set in advance. Rain at a gauge on the previous day is no longer "a finding" (weight 0.22, 90% range -0.01 to 0.47; was 0.23, 0.00 to 0.48). Forward in time, the stepwise selection now scores above the two-input model (0.697 against 0.684) and the logistic selection below (0.671); with each year hidden both still score below (0.681 and 0.660 against 0.709).

**Not regenerated.** The rain-error experiment (its code was not found). The volunteer-gauge and automated-gauge comparisons (the gauge records are not in the repository). The first two rows of the eras table were regenerated from the database but could not first be reproduced, because the earlier download is gone. Recent results by age and source in `v0.2-recent-results.md` beyond the pooled versions. `docs/inputs-tried.md` still shows the earlier figures; `B/results_all_inputs.csv` has the new ones.

**Open.** The hourly rain table's clock label appears to have moved by one hour since November (`C/REPORT.md`); the daily record is unaffected. The creek-flow columns used as candidates changed for reasons not determined. Part A's written report was returned as a message and is summarised here; its tables are in `A/`.

**Also added on 12 December 2026.** The county's weekly table for 7 December: creek mouth 173 (failed), pump station 10 (passed).

## Independent check of the paper's numbers (12 December 2026)

A model that took no part in the rebuild (Claude Sonnet 5.5) read the paper and checked about 490 figures against these outputs, recomputing the main ones from `pooled_tests.csv`. The model, Tables 1 to 4, B1, B2, C1, C2, D1 to D4 and the eased pass mark matched; no pre-rebuild figure survived; every note, table, figure and section reference resolved; the page references to Searcy et al. and Lowry et al. were right. It found nine things that were then corrected in the paper (among them 60% for 59% in B.2, 46% for 47% in D.2, 0.35 for 0.34 in F.3, "20 other ways" for 19, the tide example 57% for 58%, a pointer to the old table of tests, and an unstated indicator for the county's creek station).

Left open: the statement in A.3 that dividing years of 2014 and 2022 fit "nearly as well" as 2015 and 2022 (the checker's own search ranks that pair fifth); and figures it could not trace to a file: the rain-error experiment, the gauge comparisons, the Surfrider-only checks on sampling hour and weekday, the 74-morning agreement on E. coli, the paired mornings at the pump station after September 2026, and the dates of the coming high tides.
