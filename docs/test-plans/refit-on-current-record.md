# Refit on one rain record, and regenerate the paper's numbers

Set down on 12 December 2026, before the work was run. Plan by Claude Fable 5.2. To be run by Claude Sonnet 5.5 in three parts; main figures then recomputed with separate code by Claude Fable 5.2.

## Why

The table the model was fitted to (`docs/review/pooled_reruns_tests.csv`, 448 tests) mixes two downloads of the rain record. Its 243 county rows carry three-day rain and a ground index from an earlier download; its 205 Surfrider rows match the database as it now stands. On 28 county rows the three-day rain differs from the current record, by up to 3.3 mm (`docs/review/post-review/REPORT.md`, Addendum 2). A first refit on the current record gave weights 2.066, 0.628, -1.239 (as fitted: 2.055, 0.617, -1.227) and a cross-validated ranking score of 0.7090 (0.7078).

## What does not change

The model's form, its two inputs, the 448 tests and their results, the limit of 104, the four level cut-offs (50%, 70%, 85%), the adoption rule and its margin of 0.01, every test's design as already written in `docs/test-plans/`, and every reading rule already set. Nothing is re-chosen in the light of the new numbers. If a result changes which side of a pre-set rule it falls on (for example an input now reaches +0.01, or a weight's 90% range now excludes zero), that is reported prominently and the paper says so; it is not smoothed over.

## The record to use

Rain: `weather_daily.precip_mm` in `data/pacifica.db` as it stands in the working copy (record through 7 December 2026). Three-day rain = the test day plus the two days before. Ground index = `rain_context.ground_idx` on the test day (it is the index through the day before), which equals the index rebuilt from `weather_daily` with rates 0.90 and 0.97. Hourly rain, where a test needs it: `rain_hourly`.

## Method, for every part

1. **Reproduce first.** Before changing any input, reproduce the paper's existing figure from the existing inputs. A script that cannot reproduce the published figure is not trusted to regenerate it; say so and stop that item.
2. **Then swap in the current record** and run again, changing nothing else.
3. **Report old and new side by side**, with the size of the change.
4. Write every script and output under `docs/review/refit/`. Scripts must run from a clean start and read only the database, the files named here, and files they write themselves.

## Part A. The model and its main tables

- Rebuild the table of 448 tests from the database alone (county: `ceden_raw`, Linda Mar Beach #5, enterococcus, 3 January 2022 to 19 October 2026; Surfrider: `bwtf_lindamar`, site "Linda Mar Beach/San Pedro Creek"), confirming dates, groups and results against the existing table row for row. Save as `docs/review/refit/pooled_tests.csv`, with every column of the existing table that the paper's tests use.
- Write `pipeline/pooled_model.py`: a stand-alone script that builds that table, fits the model, cross-validates it, and writes the weights, the table and the main scores. It must not be imported by, or change, the code that produces the live forecast.
- Regenerate: the weights and their 90% ranges (2,000 re-draws within group); cross-validated and forward-in-time ranking scores for "fail" and "far over"; the ranking score's 90% range; the yearly scores; scores on dry and wet days; the grid of example chances; the four levels; the comparison with the two rules of thumb (including cut-offs matched on false alarms, the no-delay versions, and the counts of far-over tests flagged); calibration by year; the dry-day table by ground index and the table by rain; rain alone, the ground index alone, and the shuffle test; the time-of-year results; the one-model-for-two-groups conditions; the thin-extremes counts; the settings grid; the levels and chances for the ten tests after the fitted record and for 7 December; the eras table and the era paragraphs, if they depend on the rain record.

## Part B. Everything else that was tried

Every test in `docs/inputs-tried.md` (38 against the model, the same-morning creek counts, the automatic selection, the tests on parts of the record, the other shapes for the model), the simulations behind the 0.01 margin, the tide results, and the checks in Appendix F that use the model (the creek-mouth count after rain and ground index are accounted for; the groundwater stand-in; warmth). For each: reproduce, swap, report.

## Part C. The published pass mark

The table of candidate inputs for the county's tests was built from the earlier download. Rebuild it from the current record with the code that built it, confirm that its three-day rain then equals the current record's, and rerun both the full pass mark and the eased one exactly as in `docs/review/post-review/check6_eased_pass_mark.py`. If the table cannot be rebuilt, stop and report; do not patch single columns.

## How the paper is changed

Each part delivers a list of replacements: the exact words in the paper now, the exact words to put in their place, and the file and row the new figure comes from. Words change only where a number or a statement that depends on a number changes. The paragraph in Appendix A that explains the mixed record, and the sentence in the limitations that points to it, come out once the regeneration is complete; a short note of the correction stays in the repository, not in the paper.

## Then

An independent check of every number and reference in the paper against the regenerated outputs, by a model that did none of the above.
