# Part C: the published and eased pass mark on the current rain record

Work ran in the cloud container (no computer-side copy used). Everything is in `docs/review/refit/C/`.

## 1. Builder, order and changes made to run it here
Order of the chain (each reads the previous output): `build.py` -> frames.pkl; `extra.py` -> frames_extra.pkl; `rule1.py` -> rule_frames.pkl (adds p0-p2, s3, month, lag_roll); `rule2.py` -> rule_frames.pkl again (adds since1.0..since10.0). rule2 ran last. Inputs: the database, gauges.pkl, plant_flow.pkl, regional.pkl, buoy46237.pkl (as supplied, not refetched), pipeline/ledger_data.json, lmwq xlsx files. Copies are in `build/`; log `build/build.log`.
Changes: (1) feat.py line 13, REPO set to /mnt/user-data/uploads/pacifica-beach-water. (2) `run.py`, a wrapper that sets the working folder and adds it to sys.path so `python3 -I` finds the scripts. Nothing else. Pass-mark script: one line, HERE (path of the table folder), in `run_orig/`, `run_new/`, `run_mixed/`; same seeds.
Reproduction first: the pass-mark script on the ORIGINAL table gives all 1,240 rows of check6_all_rows.csv identical to the published file (max numeric difference 0; pass flags and selected variables identical).

## 2. Diagnosis, and the rebuilt table
County rows: 573, same dates, same values, same exceed/serious as the original (identical). Rebuild vs original, columns that differ (compare_cols.csv; 72 of 116 identical):
- Rain-derived: s3 on 70 rows (p0 68, p1 59, p2 65; 28 of the 243 from 2022; max 7.0 mm); log_ground 565 (max 0.031, 41 above 0.001); prev14/prev30/wy_cum/days_since_*/since*/log_event/wy_pct/log_flow/api_*; gauge-rain gr_* columns.
- After rebuild, s3 equals p0+p1+p2 from weather_daily on every row, and log_ground is log10 of rain_context.ground_idx (clipped at 1) as the builder defines it; both confirmed by construction (rule1.py and feat.py read the database).
- Hourly columns (r6, r24, r72, r168, rmax72, hrs_since_rain): differ on 54/70/79/85/12/439 rows. Finding: the old table is reproduced EXACTLY (0 differing rows in all six) if the current rain_hourly timestamps are shifted by +1 hour. So the hourly amounts are the same; the hourly clock label has moved one hour since the build. That is a definition/clock change, not new rain.
- api_*, wy_pct, log_flow: not a definition change. features.py gives rates 0.90/0.97 and the builder code is the same; the differences are small, scattered, and decay with the stores' memory (api_fast jumps after changed rain days and fades; 15 rows identical for api_fast, 236 for wy_pct, 169 for log_flow); api_slow differs on every row only because its memory (0.97/day) carries any earlier change. wy_pct also moves because the "normal" averages all years. I cannot prove it without the old daily series, but nothing suggests a rate change.
- Non-rain columns that differ: donor_sg (567 rows, median 0.14 log units), donor_rise (572), donor_pil (14): measured creek-flow table revised or gap-filled since the build (San Gregorio 8,705 days in the database; cause not determinable); temp7/temp3/tmax1 (rounding-level, max 0.14 C); coal_ec_* (4 rows, the last four tests: later Coalition data). All other 72 columns, including all bacteria-state, tide, solar, spill, plant-flow, wave columns, are identical.
Because the non-rain changes are not rain, I also ran a secondary table (`run_mixed`): original columns, with only rain-derived columns (38, listed in the script that built it) taken from the rebuild.

## 3. Results (all year, 2022 onward, 243 tests; old = reproduced original; new = full rebuild)
Table 4 (random 75/25, mean of 20; failures caught / false alarms):
| | old | new |
|---|---|---|
| most recent result | 65% / 57% | 65% / 57% |
| two-input equation | 41% / 17% | 41% / 16% |
| stepwise | 42% / 20% | 43% / 18% |
| logistic | 42% / 26% | 42% / 27% |

Table D2 (sens / spec; random 75/25 mean; 2025-26 kept back):
| | old | new |
|---|---|---|
| most recent result | 0.65/0.43; 0.56/0.48 | same |
| two-input equation | 0.41/0.83; 0.44/0.81 | 0.41/0.84; 0.42/0.81 |
| stepwise | 0.42/0.80; 0.44/0.81 | 0.43/0.82; 0.50/0.69 |
| logistic | 0.42/0.74; 0.58/0.67 | 0.42/0.73; 0.58/0.64 |
| stepwise + bacteria | 0.45/0.78; 0.38/0.81 | 0.45/0.79; 0.42/0.76 |
| logistic + bacteria | 0.40/0.74; 0.69/0.64 | 0.42/0.73; 0.62/0.67 |

Table D3 (eased rule, two-input equation; kept-back sens/spec for equation; most recent result unchanged in every row; passes):
| split | old | new |
|---|---|---|
| last year | 0.85/0.52, pass | 0.90/0.57, pass |
| last two years | 0.79/0.45, no | 0.79/0.45, no |
| random 75/25 | 0.82/0.44, 10 | 0.83/0.44, 10 |
| random 70/30 | 0.82/0.43*, 9 | 0.83/0.43, 8 |
| random 60/40 | 0.83/0.44, 4 | 0.84/0.43, 5 |
*the paper prints 0.44; the reproduced old value is 0.4348, so 0.43. I treated that cell as a change.

Sentence figures: 62% (failing share) and 65% unchanged (bacteria results, not rain). "40% to 45%" becomes 41% to 45%; "17% to 26%" becomes 16% to 27%. "82% against 65%" becomes 83% against 65%; "56% against 57%" unchanged (56.2%, 56.8%). "23 of 60" unchanged (10+8+5; was 10+9+4). "None passed with the last two years kept back, and none reached 15 of 20": still true (no eased pass at C-2 in any of the 100 model/scope/period rows; largest random count 10 of 20).

## 4. Conclusions
- No model meets the full pass mark anywhere: 0 of 1,240 split rows pass, old and new (and in the secondary table).
- Eased rule, headline case: passes with the last year kept back, fails with the last two, passes in 23 of 60 random divisions (below 15 of 20 in each). The pre-set reading is unchanged: "meets it on some ways of dividing the data and not others", not "meets the eased pass mark".
- Which pass counts moved: 44 of 100 model/scope/period/split counts changed, none across the reading's thresholds for the headline case; two last-year (C-1) pass flags changed for other models (scope A 2022 logistic with bacteria 0 to 1; scope B 2022 logistic 1 to 0; eased_passes_all_configs.csv).

## 5. Surprises and caveats
- Stepwise/logistic single-split rows (the 2025-26 column) move a lot because they are chosen from 100+ inputs: new vs mixed table differ for the stepwise model (2025-26: 0.50/0.69 new vs 0.40/0.83 mixed vs 0.44/0.81 old), so for those rows part of the change comes from donor/temperature/coal changes, not rain. The two-input equation is identical in new and mixed (it uses only s3 and log_ground). Random 75/25 averages differ between new and mixed by at most 0.008 in sensitivity and 0.013 in specificity.
- The paper's separate-code check ("17 passes in 60 random divisions") belongs to the old table; I did not change it and it needs recomputing by that model.
- Hourly clock shift above is worth a decision by the owner: current hourly columns use the database's present labelling.
