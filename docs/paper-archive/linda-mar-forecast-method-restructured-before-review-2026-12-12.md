# An experimental daily forecast of bacteria risk at the San Pedro Creek mouth, Linda Mar

Draft for comment · <time datetime="2026-12-12">12 December 2026</time> · J. Robert Wiese

Code and data: [github.com/augers-co/pacifica-beach-water](https://github.com/augers-co/pacifica-beach-water)

The body of this paper is short. Six appendices hold the detail, and each opens with a summary in italics.

## Abstract

The water at the mouth of San Pedro Creek, on Linda Mar beach in Pacifica, California, is tested for bacteria about once a week, and each result is posted days after the morning it describes. This paper describes a daily forecast for someone deciding whether to go in the water today. It gives the chance that a test at the creek mouth would fail the state standard, and sorts days into four levels of risk. It does not predict illness, and it never says the water is safe.

The forecast model has two inputs: rain over three days, and an index of how wet the ground is, calculated from past rain. Tests failed more often after rain and when the ground was dry. The model is built from 448 tests since 2022, taken by San Mateo County and by volunteers of the Surfrider Foundation. It follows a published method for California beaches (Searcy et al., 2018), with four stated changes.

Tested on years it was not built from, the model ranked days by risk with a score of 0.71, where 0.5 is a coin flip and 1 is perfect. The most recent test result scored 0.54, and the amount of rain over three days 0.59. Dozens of further inputs were tried, and none improved the score by the margin set in advance. The model does not meet the published method's standard for a yes-or-no advisory. It rests on five years of tests at one spot, and it has not yet been scored using forecast rain.

## 1. Background

Since 2022, most tests of the ocean at the mouth of San Pedro Creek have failed the state standard. The creek drains the Linda Mar valley and runs to the surf at Pacifica State Beach, known locally as Linda Mar, where the waves are popular with surfers. A test fails when its count of enterococcus, a standard marker of fecal contamination,[^epa] is above 104 per 100 mL of water, California's limit for a single sample.[^ccr] Heal the Bay has listed Linda Mar among California's most polluted beaches in each of its last four annual reports.[^htb-reports]

Three groups test the water and publish what they find.

- **San Mateo County Environmental Health** samples the ocean weekly, usually on a Monday morning, at the creek mouth (its station 5) and in front of the pump station about 200 yards north (its station 7).
- **The Surfrider Foundation's San Mateo County chapter.** Its volunteers test the ocean at the creek mouth, most often between Thursday and Saturday.
- **The Linda Mar Water Quality Coalition.** Since July 2024 its volunteers have tested four places along the creek: Linda Mar Bridge, Sanchez Adobe, Peralta Bridge and the creek mouth. Its testing is aimed partly at finding where the pollution comes from, and since 2025 it has included a genetic test for human waste.[^coalition-study]

Each result describes a morning that has passed. The county's weekly tables are usually dated two or three days after sampling (Appendix A). Someone deciding whether to go in the water today can go by the county's posted warnings, the most recent test result, and the common advice to stay out for three days after rain.

This paper adds a daily forecast: the chance that a test at the creek mouth would fail today. It is meant for people deciding whether to go in the water, and for the groups working on the problem, who can see in it when tests fail. It does not identify where the bacteria come from. What the same data suggest about that question is kept separate (Section 4.3 and Appendix F). Two things make a forecast like this practical now: the three groups publish their results, and AI tools can carry out much of the analysis under a person's direction (Appendix E).

**The published method.** The model follows Searcy et al.,[^searcy] the study behind Heal the Bay's NowCast, which issues daily water-quality predictions for California beaches.[^htb-nowcast] That study built a statistical model for each of ten beaches, covering April to October. Each morning, a model made a yes-or-no call for that day: post a warning, or not.[^s-calls] The authors began with over 100 variables per beach, such as rain, tide and wave height, and kept between 2 and 10 in each model.[^s-built] The types of variable listed for their enterococcus models include neither groundwater nor soil moisture.[^s-t3] A model was accepted only if it met a pass mark (Section 2.5).

This model departs from the published method in four ways.

1. Only inputs that can be known in advance are used, so that the model can forecast ahead. The study's call is for the same morning; it names forecasting ahead as future work,[^s-642] and the same authors later built forecasts with lead time at other sites.[^sb]
2. The model is built from tests since 2022, because failures at this beach rose sharply around then (Section 2.1).
3. The model runs all year and through storms. The published models cover April to October and make no prediction while a rain advisory is in effect.[^s-scope] Some of the worst results in this beach's record came with winter storms.
4. The published models give a yes or no. This model gives levels of risk, because none of the yes-or-no models tested for this beach met the published pass mark (Section 3.3).

**How this paper is organised.** Section 2 gives the model and how it was tested. Section 3 gives the results. Section 4 discusses what they mean for someone going in the water, what the data suggest about sources, the limits of the work, and open questions. The appendices hold the detail: the data (A), the model (B), how the inputs were chosen and what else was tried (C), the tests (D), the use of AI tools (E), and what the data suggest about where the bacteria come from (F).

## 2. Methods

### 2.1 The tests

The model forecasts the result of an enterococcus test of the ocean at the creek mouth, as sampled by the county and by Surfrider's volunteers. The two groups' recorded sampling points are within about 50 metres of each other. Counts are reported as a most probable number (MPN) per 100 mL of water. This paper applies the limit of 104 to both groups' tests; Surfrider's annual reports compare its results with the same figure.[^surfrider] In this paper, "fails" means only that the count was above 104. Whether either group posted a warning is a separate matter. A test above 312, three times the limit, is called "far over".

The model is built from 448 tests taken from 3 January 2022 to 19 October 2026: 243 by the county and 205 by Surfrider. Of these, 289 failed (65%) and 123 were far over. Earlier tests are left out because the beach changed. In the county's record, 9% of tests failed in 2000-2013, 35% in 2014-2021 and 62% since 2022 (Appendix A).

The two groups' tests share one model. A test set down in advance found that one model forecast each group's tests at least as well as a model built from that group alone (Section 3.5).

### 2.2 The two inputs

**Rain.** No rain gauge with a complete public record was found in the valley, so the model uses daily rain for the watershed from ERA5, a widely used weather record that reconstructs past conditions from observations,[^era5] obtained through the Open-Meteo service.[^openmeteo]

**Ground wetness.** It is represented by a ground index: a single number calculated from rain. It keeps a running tally of recent rain: each day's rain enters a fast store that drains into a slow store, and the slow store loses about 3% of its contents a day. The index therefore rises after storms and falls through dry spells (Figure 1). It is not a reading of soil moisture or of the water table. The public record of the valley's monitoring wells ends in 2016, so no such reading is available. The index mostly marks the dry season: it is lowest from August to October, when the weather is also warm and the creek is low. Appendix A gives its calculation.

![Daily rain and the ground index built from it, October 2023 to September 2026](figures/fig_ground_wetness_and_rain.png)

*Figure 1. Daily rain (top) and the ground index calculated from it (bottom), 1 October 2023 to 30 September 2026. The index rises after storms and falls through dry spells, and is lowest from August to October (shaded). It is drawn on a logarithmic scale, on which a steady fall of about 3% a day appears as a straight line.*

On a forecast morning, three things are known: the forecast rain for that day, the estimated rain for the two days before, and the index through the day before.

### 2.3 The model

The model is a binary logistic regression: an equation that turns its inputs into the chance of one of two outcomes, here a failed test or a passed one. A related study of 25 California beaches found this to be one of the two kinds of model that performed best.[^thoe]

```latex
z = 2.055 + 0.617 \ln(1 + R_3) - 1.227 \log_{10}(G)
```

```latex
P(\text{fail}) = \frac{1}{1 + e^{-z}}
```

In the equation, R3 is the rain, in millimetres, on the day plus the two days before. G is the ground index through the day before, with any value under 1 set to 1. The terms ln and log10 are logarithms, which compress large numbers. This is why each extra millimetre of rain, or step of wetness, counts for a little less than the one before.

The first line combines the two inputs into a score, z. The second line converts that score into a chance between 0% and 100%. The numbers 2.055, 0.617 and -1.227 are the weights. They were found by fitting the equation to the 448 tests: choosing the three numbers so that the chances the equation gives match what happened in those tests as closely as possible (Appendix B). Rain raises the chance of a failed test. Wet ground lowers it, and dry ground raises it.

Table 1 shows what the equation gives, for three states of the ground and three amounts of rain.

| Ground | No rain | 5 mm in three days | 25 mm in three days |
|---|---|---|---|
| Wet (index 150, typical of a wet winter) | 35% | 62% | 80% |
| Medium (index 30) | 56% | 79% | 91% |
| Very dry (index 4, typical of August to October) | 79% | 92% | 97% |

*Table 1. What the equation gives, ordered by ground index from wet to very dry. Read down a column for the effect of the ground, and across a row for the effect of rain.*

These figures are the equation's output. Counts of what happened are in Appendix B. The bottom-right corner is thinly tested: six tests in the record had more than 10 mm of rain on ground drier than index 25. All six failed.

For everyday use, the chance is grouped into four levels. The cut-offs between levels were chosen for this paper. The last four columns show what happened in tests the model had not seen when it was fitted (Section 2.5).

| Level | Chance of failing | Tests | Failed | Far over | In plain odds |
|---|---|---|---|---|---|
| Lower than usual | under 50% | 118 | 42% | 11% | about 4 in 10 tests fail |
| Usual | 50% to 70% | 121 | 59% | 13% | about 6 in 10 fail |
| High | 70% to 85% | 156 | 78% | 36% | nearly 8 in 10 fail |
| Very high | 85% and over | 53 | 89% | 72% | nearly 9 in 10 fail |

*Table 2. The four levels, with what happened on hidden years.*

None of the levels means the water is safe. The forecast says when the water is less likely and more likely to fail a test. Some tests do come back within the standard: 159 of the 448, or 35%. But this work found no reliable way to forecast which days those will be, and a passing test describes only one sample at one moment.

### 2.4 How the inputs were chosen

Rain and ground wetness were picked by judgment, after looking at the test results. Inputs picked that way can flatter a model, because whoever picked them had already seen the results. So two checks followed. An automatic selection was run over 50 candidate inputs, and 38 further tests each added or swapped a single measure. An input was to be adopted only if it raised the score on hidden years (Section 2.5) by at least 0.01, a margin set in advance. With 448 tests, a small real effect would usually fail that margin. Appendix C gives the rule, the candidates and every result.

### 2.5 How the model was tested

Any model looks good when judged on the data it was built from. The fair test is how it does on results it has not seen. Two separate tests of that kind were run.

**The main test is cross-validation.** One year's tests, from both groups, are set aside. The equation is fitted to the other four years and then used to predict the hidden year. This is repeated for each year from 2022 to 2026, and the results are combined (Figure 2). Every score in this paper comes from this test unless it says otherwise.

![Cross-validation: each of five years hidden in turn](figures/fig_how_the_forecast_was_tested.png)

*Figure 2. Cross-validation. In each of five rounds, one year's tests are hidden. The model is built from the other four years and used to predict the hidden year. The five sets of predictions are then combined and scored.*

**A second test, forward in time, checks the first.** Cross-validation builds the model from the other four years, including years that came after the hidden one, which a real forecast never has. So the tests of 2024, 2025 and 2026 were also each predicted from earlier years only. That leaves less data to build from, and the score was slightly lower: 0.68, against 0.71 from cross-validation.

**Three measures.** The first is used throughout this paper. The other two apply when a model, or a simpler rule, is used to flag days. To flag a day is to say, before the result is known, that its test is likely to fail.

- **Ranking score.** Take one failed test and one passed test at random. The ranking score is how often the model gave the failed one the higher chance. A score of 0.5 is a coin flip and 1 is perfect. Its technical name is the area under the ROC curve, or AUC.[^hanley] It is reported for "fail" (over 104) and for "far over" (over 312).
- **Sensitivity.** Of the tests that failed, the share that came on days that had been flagged. These are the failures caught.
- **Specificity.** Of the tests that passed, the share that came on days that had not been flagged. The rest, passing tests on flagged days, are false alarms.

Sensitivity and specificity pull against each other: a rule that flags every day catches every failure, and turns every passing test into a false alarm.

**Calibration.** A model is calibrated if its stated chances match what happens: of the days given about a 70% chance, about 70% should fail. This is checked level by level and year by year.

**The published pass mark.** Searcy et al. accepted a model only if it met three conditions, both on the data used to build it and on data kept back for testing.[^s-636] It had to catch more than 30% of failing tests. It had to catch at least 10 percentage points more of them than the "current method", in which the most recent test result decides whether a warning is posted. And it had to raise false alarms on fewer than 15% of passing tests. To see whether a model for this beach could meet that pass mark, the published procedure was run on the county's tests (Appendix D).

### 2.6 What the forecast was compared with

To judge whether the forecast is worth having, it was compared with the guidance people already have. Two rules of thumb were scored on the same tests as the model.

- **The most recent result.** Flag the day if the most recent creek-mouth test failed. That test is the latest one, by either group, sampled 2 to 14 days before, which exists for 447 of the 448 tests. This is the rule at its fastest: it assumes each result was public two days after sampling.
- **The three-day rain rule.** Flag the day if 0.1 inch (2.5 mm) or more of rain fell on the day and the two days before. The threshold is this paper's choice; 0.5 inch was also tried.

Flagging every day is shown beside them as a reference point. It catches every failure and raises every possible false alarm.

For each day, the model gives a percentage: the chance that a test would be over the limit. It does not flag days itself. To compare it with a rule that flags days, the percentage needs a cut-off, and every day at or above the cut-off counts as flagged. A lower cut-off flags more days, which catches more failures and also raises more false alarms, so the cut-off was set separately for each comparison, at the level where the model raised false alarms as often as the rule it was being compared with.

### 2.7 Assumptions

The model rests on five assumptions. Each could be wrong.

1. The next few years will behave like 2022 to 2026. The beach has changed sharply twice already.
2. The reconstructed rain is close enough to what fell in the valley.
3. A tally of past rain is a fair stand-in for how wet the ground is.
4. One sample, at one spot, on one morning, can stand for that day.
5. The county's and Surfrider's tests measure the same water closely enough to share one model (Appendix D).

### 2.8 Use of AI tools

This paper was produced with substantial help from AI models made by Anthropic, chiefly Claude Fable 5.2. Under the author's direction, the models wrote and ran the analysis code, proposed the model's two inputs and the tests of further inputs, and drafted and revised the text. The author set the questions, decided what the forecast may and may not claim, and reviewed every section. AI models can make errors that read as confident. To catch them, tests were written down before they were run, the main figures were recomputed by a separate model, and the code and data are published with the paper. Not everything has had a second check. Appendix E says what has and what has not.

## 3. Results

### 3.1 Comparison with existing guidance

Table 3 sets the forecast beside the two rules of thumb.

| Guide | Failures caught: of every 100 tests that failed, how many came on flagged days | False alarms: of every 100 tests that passed, how many came on flagged days | Ranking score |
|---|---|---|---|
| Forecast at "high" or "very high" | 58 | 26 | 0.71 |
| Forecast at "usual" or above | 83 | 57 | 0.71 |
| The most recent test failed | 68 | 60 | 0.54 |
| Three-day rain rule, 0.1 inch | 27 | 12 | 0.59 |
| Flag every day (reference point) | 100 | 100 | 0.50 |

*Table 3. The forecast beside two rules of thumb and a reference point, on the 447 tests that had a creek-mouth test 2 to 14 days before (288 failed, 159 passed). The forecast's figures are cross-validated. The ranking scores are those of the forecast's chance, the most recent test's count and the three-day rain total.*

Compared with going by the most recent test result, the forecast did clearly better. In these 447 tests, going by the most recent result was barely better than a coin flip. It correctly flagged 68% of the tests that failed, but it also raised false alarms on 60% of the tests that passed. With its cut-off set to raise the same share of false alarms (a chance of 47% or more), the forecast caught 86% of the failures.

The most recent result also adds little on top of the forecast. Among days the forecast put at "very high", 87% of tests failed when the most recent result had passed and 89% when it had failed. Among "lower than usual" days, the figures were 41% and 44%. Adding the most recent result to the equation itself is a separate test, reported in Appendix C.

The rain rule was usually right when it flagged a day, and it rarely did. It caught only 27% of the failures, because most failures came with no rain. With its cut-off set to raise the same share of false alarms as the rain rule (a chance of 79% or more), the forecast caught 31% of the failures. At 0.5 inch, the rule flagged 15% of failures and 4% of passes. The model's advantage is on dry days, where the rain rule says nothing and the model still separates higher-risk days from lower.

Of the 123 tests far over the standard, the forecast at "high" or above flagged 94. The most recent result flagged 89, and the rain rule 54.

### 3.2 Whether the stated chances matched what happened

Level by level, the model's chances matched what happened on hidden years (Table 2 and Figure 3a). Year by year they were close. In 2026, a partial year, tests failed somewhat less often than the model expected: 57% against 62% (Appendix D).

Each input can also be checked directly. On days without rain, the share of tests that failed fell from 75% on the driest ground to 29% on the wettest (Figure 3b). Sorted by rain over three days, it rose from 60% with no rain to every test with 40 mm or more (Appendix B).

![What the forecast gave beside what happened, by forecast level and by ground index](figures/fig_forecast_against_what_happened.png)

*Figure 3. What the forecast gave beside what happened, on hidden years. Bars show the share of tests that failed. Diamonds show the model's average chance for the same tests. (a) All 448 tests, by forecast level (Table 2). (b) The 331 tests with under 1 mm of rain, by ground index (Table B1).*

For results far over the limit, the ranking score was 0.76.

### 3.3 The published pass mark

No model tested here met the published pass mark. The published procedure was run on the county's tests, for the study's scope and for this paper's. Every model it produced fell short, and so did the two-input equation (Appendix D).

The reason lies in the beach's record. With 62% of the county's tests failing, simply repeating the most recent result already catches 65% of failures. The best models caught 40% to 45% of failures and raised false alarms on 17% to 26% of passing tests, above the 15% allowed. The study's authors eased the false-alarm condition at their two most polluted beaches.[^s-eased] This paper holds its models to the full pass mark.

This is why the forecast gives levels of risk.

### 3.4 Tests after the fitted record

The model was fitted to tests through 19 October 2026. Ten tests came after that date: six from the county's weekly tables, which are provisional (Appendix A), and four from Surfrider.

| Test day | Group | Result (MPN) | Outcome | Level, from the weather that occurred |
|---|---|---|---|---|
| 22 October | Surfrider | 1,259 | failed, far over | Very high |
| 26 October | County | 75 | passed | High |
| 2 November | County | 309 | failed | Very high |
| 9 November | County | 1,250 | failed, far over | Usual |
| 13 November | Surfrider | 10,112 | failed, far over | Very high |
| 16 November | County | 4,106 | failed, far over | Very high |
| 21 November | Surfrider | 583 | failed, far over | Very high |
| 23 November | County | 364 | failed, far over | High |
| 27 November | Surfrider | 884 | failed, far over | High |
| 30 November | County | 1,050 | failed, far over | High |

*Table 4. Creek-mouth tests after the fitted record. The levels are worked out from the rain that actually fell. The date of the county's 23 November sample is inferred from the name of the county's file, whose own date line gave the previous week's date.*

Nine of the ten failed. The model put eight of those nine at "high" or "very high" and one at "usual", and it put the one passing day at "high". Ten tests in one wet autumn are far too few to judge a forecast that deals in odds.

One more day belongs on the record. For Monday 7 December the model gives 38%, "lower than usual": no rain for three days, on wet ground. The county's update two days later listed stations 5 and 7 among the sites posted with a warning, based on that morning's samples. The counts were not yet public when this was written. On "lower than usual" days about four tests in ten fail, and the name should not be read as reassurance.

### 3.5 Other checks

**One model served both groups' tests.** On the county's tests, the combined model scored 0.733, against 0.726 for a model built from the county's tests alone. On Surfrider's tests it scored 0.680, against 0.659. It ranked Surfrider's tests less well than the county's, for reasons not found (Appendix D).

**Nothing else that was tried earned a place.** The automatic selection built models that did worse on hidden years than the two-input model: 0.671 and 0.646, against 0.708. None of the 38 single measures raised the score by 0.01. They included the most recent test result, the Coalition's creek-mouth count from the week before, sea level, wave height, air temperature, sunshine and the time of year (Appendix C).

**The tide at the moment of sampling appears to matter.** With rain and ground wetness accounted for, tests taken at a higher tide failed less often, clearly in Surfrider's tests and not in the county's. A forecast for a whole day cannot use the tide at one moment, so this is reported as a finding about what affects a result (Appendix C).

## 4. Discussion

### 4.1 What the results mean for someone going in the water

The forecast cannot say "go" or "don't go". It can say what share of tests have failed on days like today (Table 2). That is more than the most recent result can say, and it is available on dry days, when the rain rule says nothing.

Three other things are worth knowing alongside it: where on the beach you are (Section 4.2), the most recent posted results with their dates, and the county's postings, which are the official word. The forecast is for a test taken at one spot on one morning. People go in the water at other times, and along the whole beach.

### 4.2 Where on the beach

About 200 yards north of the creek mouth, in front of the pump station, the county samples a second place (station 7). It fails far less often than the creek mouth (station 5).

| | Mornings | Pump station failed | Creek mouth failed |
|---|---|---|---|
| All paired mornings | 96 | 7 (7%) | 61% |
| No rain in the three days before | 76 | 2 (3%) | 59% |
| Rain in the three days before (1 mm or more) | 20 | 5 (25%) | 70% |

*Table 5. The county's two ocean sampling places on the same mornings, 8 July 2024 to 14 September 2026. Pump-station results are from the Coalition's spreadsheets. One morning, 30 March 2026, is left out because both places are entered with negative counts, which cannot be right.*

On no morning did the pump station fail while the creek mouth passed. The county's weekly tables add ten paired mornings from 21 September to 30 November 2026. The pump station failed on one of them, 30 November (1,414), when the creek mouth also failed.

Going by this record, moving north to the pump station lowers the odds most on dry days. After rain, the pump station has often failed too. With eight failures in all, it does not yet have enough for a model of its own.

### 4.3 What the pattern suggests about sources

The forecast says when tests fail. It does not say where the bacteria come from, and nothing in Sections 2 and 3 depends on the answer. The same data do bear on the question. Appendix F sets out what they show as of December 2026. In brief:

- **Most failures came without rain.** Of the 289 failed tests, 199 (69%) had under 1 mm of rain in the three days before. Some source does not depend on rain.
- **In dry weather, the count rises along one stretch of the creek.** The Coalition's counts are higher at Peralta Bridge than at Sanchez Adobe, upstream of it.
- **The Coalition's genetic tests found a marker of human waste in the creek,** at several times a risk threshold in its samples from January to May 2026.[^coalition-pcr]
- **That marker and the bacteria counts did not rise and fall together** on the dates sampled so far. A high bacteria count is therefore not, by itself, a measure of how much human waste is present.

None of this identifies the source. Leaking private sewer lines are one explanation, and the evidence so far neither confirms it nor rules it out.

### 4.4 Limitations

**The lowest level still fails.** On "lower than usual" days about four tests in ten fail (42%).

**It forecasts a test, not illness.** The test is a marker of fecal contamination, which can make people ill. The model has no data on how often people become ill at this beach. A study of surfers in San Diego found higher rates of illness after surfing in dry weather, and higher still after rain.[^arnold]

**It does not meet the published pass mark.** No model tested here does (Section 3.3). Its levels are rough odds.

**The inputs were first picked by judgment.** The two inputs were chosen with test results in view. They then survived the automatic selection. Scores on hidden years are therefore somewhat flattering.

**Five years, one era.** The model rests on 448 tests. Its ranking score has a 90% uncertainty range of 0.67 to 0.75. The uncertainty ranges in this paper treat each test as independent of the others. Tests close together in time are not, so the true ranges are somewhat wider. The effect of ground wetness belongs to the period since 2022: in the county's record it is weak in 2014-2021 and absent before. If the beach changes again, the second input may stop working. Only the effect of rain has held for the whole record.

**Two groups' tests.** The model ranks Surfrider's tests less well than the county's (Appendix D), for reasons not found. Ten of Surfrider's 205 recorded sampling times fall between 21:50 and 04:55 and were left out of the tide and sampling-hour tests; others may also be entry errors. On the two days when both groups sampled, their counts were close (31 and 30; 2,146 and 2,851). Where each group takes its sample relative to the creek's outflow is not established here. It bears on combining the two groups and on the tide result.

**Thin experience at the extremes.** Only one of the fitted tests had more than 75 mm of rain in three days. Thirteen had more than 10 mm of rain on ground drier than index 50, all of which failed, and six of those were on ground drier than index 25.

**Rain forecasts and lead time.** Every test in this paper used the rain that actually fell, taken from the ERA5 record. A live forecast has to rely on forecast rain. In a check on the county's tests, the day's rain was deliberately made wrong at random (amounts off by a factor of two, a quarter of light showers missed, stray showers added); the ranking score fell from 0.73 to 0.71 and the level changed on 10% of days. How well the model does when it must rely on forecast rain, from one to six days ahead, has not yet been measured.

**The inputs are stand-ins.** The rain is reconstructed, not measured in the valley; two gauges tried in its place did no better. The ground index is built from rain alone. Over the years when both exist, it tracks the valley's wells with a correlation of 0.75, where 1 would be a perfect match.

**One spot, one sample.** The model forecasts the result of a test at the creek mouth. On 74 mornings when the county and the Coalition both tested the creek mouth for E. coli, a different indicator, they agreed on pass or fail 80% of the time.

**This winter is outside the record** (Section 4.5).

**Provisional results.** On one of the 27 days compared, the county's weekly table and the state's database differed (Appendix A). Results taken from the weekly tables are replaced by the state's copy when it arrives.

### 4.5 Open questions and future work

The questions below are for anyone who wants to improve forecasting at this beach or to understand its pollution better.

This winter's sea is outside the fitted record. A strong to very strong El Niño is under way,[^cpc] and NOAA has reported record water levels along the California coast.[^nos] At San Francisco, the nearest NOAA station with observed water levels, the sea averaged 0.21 m (about 8 inches) above the predicted tide from 9 June to 9 December 2026. In the next-highest years since 2000, 2015 and 2023, it averaged 0.11 m. The marine heat wave off California this autumn lies mainly to the south.[^iea] The fitted record holds few days like these, so the tests in Table C1 cannot say whether such water matters.

**Leads for a better forecast.** Appendix C lists nine (Table C2), each with what the record shows so far and what would help. Four stand out: samples taken at low and high tide on the same days; a measured record of groundwater or of the creek's level, to replace the ground index; creek-mouth and ocean samples from the same mornings; and scoring the forecast days ahead, which the daily log now makes possible.

**Questions about sources.** Three follow from Appendix F, and the Coalition's genetic testing continues. Does the human marker rise with wet ground, or did it simply rise over the months sampled? More dates, across a second year, would tell. Is human waste reaching the creek in the dry season, when bacteria counts are high and the marker has been low? A human tracer that lasts longer in the creek than the marker, measured in the dry season, would bear on that. And under what conditions do the marker and the bacteria counts agree? That needs the Coalition's readings themselves; this paper worked from its published chart and summaries.

This model should not be carried to another beach. Searcy et al. found that a "one size fits all" approach was not possible, and that each beach needs a model built from its own record.[^s-641] Later work has begun to test how well models built at some beaches predict results at others.[^elahi] What can be reused is the procedure in this paper and its code.

An improvement is judged by the rule in Appendix C, and against the daily log. The model's inputs, weights and level cut-offs change only when a tested improvement bears out, so that its logged forecasts can be judged fairly. Each day's forecast is recorded before the test it forecasts and later compared with the result. The model could be withdrawn or rebuilt if a year of logged forecasts shows that it does no better than the most recent test result, or that its levels do not separate results.

## 5. Conclusion

A model with two inputs, built from public rain records, ranked days at the San Pedro Creek mouth by risk better than the most recent test result or the three-day rain rule, on the five years tested. A wide search for better inputs found none that holds up on years the model has not seen. The forecast is often wrong, it rests on five years at one spot, and it never says the water is safe.

The model is published with its data, its code and its limits so that others can check it, challenge it and improve it. That invitation is open to anyone: people who surf and swim at Linda Mar, the groups who test the water, students, and researchers who build forecasts like this for other beaches.

- **Check the numbers.** The repository's open-data folder holds the data and a guide to checking the model: in a spreadsheet, with one command, or from the whole database.
- **Propose a change or report a problem.** Open an issue on the repository. Say what was run, what came out and what was expected. A wrong number, a better input or a disagreement with the approach are all welcome.
- **Bring a record this paper lacks.** Measurements of the creek or of groundwater in the valley, or samples of the creek mouth and the ocean from the same mornings, would make the leads in Section 4.5 testable.

Three questions on which a specialist could help most: whether ground wetness and the time of year can be told apart with a better design; how best to judge a forecast that gives odds at a beach where most tests fail; and what, in this winter's unusual sea, is worth measuring.

## Acknowledgements, data and code

**Acknowledgements.** The test results used in this paper come from San Mateo County Environmental Health, the volunteers of the Surfrider Foundation's San Mateo County chapter, and the volunteers of the Linda Mar Water Quality Coalition. This paper did none of the sampling and depends on all of it. Naming a group here does not mean that group endorses this work.

**Bacteria tests.** San Mateo County's ocean and creek results from California's public water-quality databases ([fecal indicator bacteria results](https://data.ca.gov/dataset/surface-water-fecal-indicator-bacteria-results) and [beach postings](https://data.ca.gov/dataset/beach-water-quality-postings-and-closures), State Water Resources Control Board), and from the county's weekly results tables in its [public folder](https://drive.google.com/drive/folders/171NAXgey8FhasyTF34tdYJafFUIFNhK-); Surfrider's [Blue Water Task Force](https://bwtf.surfrider.org/) results for the creek mouth; the Linda Mar Water Quality Coalition's [four creek sites](https://www.lindamarwaterquality.org/test-results), from its spreadsheets and its postings on the Blue Water Task Force website.

**Weather and water.** Daily rain and air temperature from the ERA5 record through [Open-Meteo](https://open-meteo.com/en/docs/historical-weather-api) (generated using Copernicus Climate Change Service information); rain gauges (a CoCoRaHS volunteer gauge in Pacifica; Pilarcitos Dam, California Data Exchange Center); tide predictions from NOAA station [9414131](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414131) at Half Moon Bay, used with no adjustment for Linda Mar, and observed water levels from NOAA station [9414290](https://tidesandcurrents.noaa.gov/stationhome.html?id=9414290) at San Francisco; a nearshore wave buoy; and [USGS stream gauges](https://waterdata.usgs.gov/) on neighbouring creeks (Pescadero 11162500, San Gregorio 11162570, Pilarcitos 11162630).

**Groundwater.** Monitoring-well readings in the valley from California's [GeoTracker](https://geotracker.waterboards.ca.gov/), 2002 to 2016.

**Code.** Everything is in the project's repository, [github.com/augers-co/pacifica-beach-water](https://github.com/augers-co/pacifica-beach-water). The test notes are in `docs/test-plans`, and the tables behind them in `docs/review`; `pooled_reruns_tests.csv` there lists the 448 fitted tests with their inputs. The documents `docs/inferences.md` and `docs/data-sources.md` define each derived quantity and list every source, with its link, its terms of use and its limits. Forecasts are logged daily in the open-data folder.

## Appendix A. The data in detail

*In plain terms: results reach the public two days or more after sampling. The ground index is a running tally of past rain. Failures at this beach rose in two steps, around 2014 and 2022, which is why the model is built only from tests since 2022.*

### A.1 When results become public

Results reach the public after the morning they describe. In the files examined for this paper, the county's weekly results tables were usually dated two or three days after sampling, and in some cases a week or more after. On 9 December 2026, the newest county result for this beach in the state's database was from 19 October. On Surfrider's website, creek-mouth results for 2026 were recorded as published a median of 2.7 days after sampling. The comparison in Section 2.6 assumes the fastest case, two days.

Results taken from the county's weekly tables are treated as provisional until the state's database confirms them. On 26 of the 27 sampling days found in both, the numbers matched.

### A.2 How the ground index is calculated

The index is built from daily rain in two steps. A fast store, F, keeps 90% of its contents each day and takes in half of that day's rain and half of the previous day's. A slow store, G, keeps 97% of its contents each day and takes in a tenth of the fast store. G is the ground index. The rates were set by judgment and were not fitted to the bacteria tests. The repository's `docs/inferences.md` gives the full definition and the checks made on it.

### A.3 Why the model is built from tests since 2022

The model is built only from tests since 2022, because the beach changed. The county's record at station 5 goes back to 2000 (1,265 tests). The share of tests failing rose in two steps (Figure A1). A search for the two dividing years that best split the record puts them at 2015 and 2022, with 2014 and 2022 fitting nearly as well. This paper groups the record into three eras, the second beginning in 2014.

![Share of the county's tests failing each year at the creek mouth, 2000 to 2026](figures/fig_tests_failing_by_year.png)

*Figure A1. The share of the county's tests at station 5 that failed each year, 2000 to 19 October 2026 (1,265 tests, about 50 a year; 20 in 2004 and 41 in 2026). The labels give the share for each of the three eras in Table A1.*

| Era | Tests | Share failing | Weight on rain | Weight on ground wetness | Score on hidden years |
|---|---|---|---|---|---|
| 2000-2013 | 640 | 9% | 0.75 | -0.04 | 0.68 |
| 2014-2021 | 382 | 35% | 0.71 | -0.43 | 0.62 |
| 2022-2026 | 243 | 62% | 0.77 | -1.36 | 0.73 |

*Table A1. The model's equation fitted separately to each era of the county's tests at station 5. Fitting means choosing the weights in the equation so that it matches past results as closely as possible. Section 2 explains the weights and the score.*

The weight on rain came out about the same in all three eras: in this record, the effect of rain has been steady for 26 years. The weight on ground wetness was nil in the first era, small in the second and large in the third.

The same shift shows without any model. Take the county's tests on days with no rain (under 1 mm in three days) and divide each era's into thirds by the ground index, from driest to wettest. The share of tests failing was 5%, 4% and 6% in 2000-2013. It was 34%, 27% and 22% in 2014-2021, and 78%, 53% and 37% since 2022. The rise in failures on dry ground, late in the dry season, is recent.

Earlier years still serve as a check. On the county's record, the equation fitted to earlier years ranks the 2022-2026 days almost as well as one fitted to those years (scores of 0.69 to 0.72, against 0.73; Section 2.5 explains the score). But its stated odds are far too low. Fitted to 2000-2013, 2014-2021 or 2000-2021, it predicted on average that 9%, 33% or 18% of recent tests would fail; 62% did. Combining all years into one fit does the same.

## Appendix B. The model in detail

*In plain terms: the three numbers in the equation were found by a standard statistical fit, and a second routine gave the same numbers. Both effects, of rain and of ground wetness, are larger than chance would explain. Each shows directly in simple counts of the tests, without any model.*

### B.1 How the weights were found

The weights were derived through a logistic regression, fitted in the standard way (by maximum likelihood). For any trial set of three numbers, the equation gives each of the 448 tests a chance of failing. Each test either failed or did not. The fit picks the three numbers under which what actually happened was most probable overall. All three are found together in this way, including the first, 2.055, which sets the starting level before rain and ground wetness are taken into account.

The search is done by Newton's method, the usual routine for an ordinary (unpenalised) fit of this kind, written out in the project's own code in Python 3.13 with the NumPy library (version 2.5). As a check, the weights were recomputed with a separate routine, the BFGS optimiser in the SciPy library (version 1.18), and agreed to four decimal places.

The weights summarise two patterns that show in the tests directly. With no rain, 60% of tests failed; with 40 mm or more over three days, every test did (Table B2). On days without rain, 75% of tests failed on the driest ground and 29% on the wettest (Table B1). The positive weight on rain expresses the first pattern: more rain raises the chance of a failed test. The negative weight on ground wetness expresses the second: drier ground raises it.

To see how certain the weights are, the equation was refitted 2,000 times on random re-draws of the tests. Nine times in ten, the weight on rain fell between 0.46 and 0.80, and the weight on ground wetness between -1.58 and -0.93. These are 90% uncertainty ranges. Neither includes zero, so in this record both effects are distinguishable from chance.

### B.2 The two patterns, counted directly

The second input, ground wetness, can be checked directly on dry days. Of the 448 tests, 331 had under 1 mm of rain in the three days before. Sorted by the ground index, the share that failed fell from 75% on the driest ground to 29% on the wettest, with no rain in any of them.

| Ground index | Tests | Failed | Model's average chance |
|---|---|---|---|
| Under 6 (driest) | 71 | 75% | 80% |
| 6 to 15 | 66 | 71% | 72% |
| 15 to 40 | 67 | 63% | 59% |
| 40 to 100 | 71 | 58% | 46% |
| 100 and over (wettest) | 56 | 29% | 38% |

*Table B1. Tests with under 1 mm of rain in three days, by ground index. The model's chances are from hidden years.*

In Table B1 the match is close on drier ground and looser on wetter ground: the model's chance was too low in the fourth row and too high in the fifth. With 56 to 71 tests in a row, gaps of this size can arise by chance.

The first input, rain, can be checked the same way. Sorted by rain over the three days, the share of tests that failed rose from 60% with no rain to every test with 40 mm or more.

| Rain over three days | Tests | Failed | Model's average chance |
|---|---|---|---|
| None | 265 | 60% | 59% |
| Under 1 mm | 66 | 62% | 62% |
| 1 to 5 mm | 40 | 65% | 71% |
| 5 to 15 mm | 34 | 79% | 80% |
| 15 to 40 mm | 31 | 81% | 82% |
| 40 mm and over | 12 | 100% | 91% |

*Table B2. All 448 tests, by rain on the test day and the two days before. The model's chances are from hidden years.*

### B.3 Reading the effect of dry ground

The link between drier ground and higher risk needs careful reading. The ground index mostly marks the dry season: the ground is driest in late summer and autumn, when the weather is also warm and the creek is low. It also captures that the same rain does more harm after a dry spell. Divide all the tests into thirds by the ground index. With 1 to 10 mm of rain, 86% of the tests in the two drier thirds failed (37 tests), against 52% in the wettest third (25 tests). This is a pattern in when tests fail. What causes it is a separate question. Appendix F elaborates on what the data say about sources.

## Appendix C. How the inputs were chosen, and what else was tried

*In plain terms: the two inputs were picked by judgment, so they were checked against an automatic selection from 50 candidates and against 38 other measures tried one at a time. A rule set in advance decided whether anything was added. Nothing passed it. The tide at the moment of sampling appears to affect results, but a forecast for a whole day cannot use it.*

### C.1 The rule

The model's two inputs were picked by judgment. Rain and ground wetness were proposed after looking at the test results. Inputs picked that way can flatter a model, because whoever picked them had already seen the results. So two checks followed. An automatic selection was run over every candidate input, to see whether a procedure working without that knowledge would build a better model. And further measures were added to the model one at a time. Both were judged by one rule.

The rule is this. An input, or an automatically selected set of inputs, is adopted only if it raises the ranking score on hidden years (Section 2.5) by at least 0.01 on the same tests, without lowering it by more than 0.01 on the county's tests or on Surfrider's tests taken separately. An input that is not adopted is still reported as a finding if the 90% uncertainty range of its weight excludes zero and it does not lower the score.

The margin of 0.01 rests on a check. When a meaningless input (real tide heights shuffled among the tests) was added to the model 600 times, the score rose by 0.01 or more in fewer than 1% of tries, and it usually fell slightly. Across many inputs a lucky pass becomes likely, so the number tried is reported.

The margin has a cost. With 448 tests, a small real effect usually fails it. In a simulation in which the fitted effect of tide height was exactly true, the typical gain in the score was 0.005, and it reached 0.01 in about a quarter of runs. This is why an input can be reported as a finding without being adopted. Small gains did not add up for the inputs tested here: on the 438 tests with a sampling time, tide height and the highest predicted high water each gave +0.004 alone, and +0.003 together, because they describe much the same thing.

The automatic selection took in every candidate input that can be known ahead of time, 50 in all: 23 measures of rain, 11 indices built from rain, 3 of air temperature, 2 of sunshine, 1 of sea temperature, 5 of waves, 3 of the tide at a fixed 09:00, and 2 for the time of year. Both of the published study's selection methods were used: stepwise regression, and a logistic regression whose variables are chosen by cross-validation. Each year was hidden in turn, and the whole selection was redone from scratch each time, so that no hidden year could influence what was picked.

In 38 further tests, all listed with their results in the repository's `docs/inputs-tried.md`, a single measure was added to the two-input model or put in place of one of its inputs: measures of the tide and sea level, the hour and day of sampling, recent test results from the ocean and from the creek, wave height at a buoy, a stand-in for groundwater, air temperature and sunshine averaged over earlier days and weeks, the time of year, and the inputs the automatic selection picked most often. Table C1 gives the main ones.

Two tide measures describe a whole day and are candidates like any other: whether the tide was dropping through mid-morning, and the highest predicted high water in the 24 hours before. Measures of the tide at the moment of sampling, and the hour of sampling itself, are not candidates, because the forecast is for a whole day. They were scored in the same way and are reported separately, as a question about what affects a result (C.2).

Each test was set down in a short note before it was run: what would be tested, on which data and how it would be scored. The notes and their results are in the repository's `docs/test-plans` folder. The AI models used in this work proposed and wrote these tests (see Use of AI tools); the author decided whether any result changed the model.

### C.2 The results

Two searches looked for a better model: the automatic selection from 50 candidate inputs, and 38 tests of single measures. Neither produced a model or an input that met the rule in C.1.

The automatic selection built models that did worse on hidden years than the two-input model. With each year hidden in turn, the ranking score was 0.708 for the two-input model, 0.671 for stepwise selection and 0.646 for logistic selection. Tested only forward in time (2024 to 2026), the three scored 0.683, 0.689 and 0.683. The selection never picked air temperature, wave height, wave power or swell direction.

Table C1 gives the single measures. Each figure with a sign is the change in the ranking score on hidden years when that measure was added to the two-input model.

| Measure | Change in the score |
|---|---|
| Time of year, in place of ground wetness | 0.687 against 0.708. |
| Rain measured at a gauge on the previous day (the model's own rain is reconstructed, not gauged) | +0.003. A finding. |
| Whether the tide was dropping through mid-morning (lower at 10:00 than at 08:00) | +0.002. |
| Highest predicted high water in the 24 hours before | +0.003. |
| Sea level above the predicted tide; highest observed water in 48 hours | -0.001 and -0.006 (397 and 398 tests). |
| Air temperature (mean and maximum) and sunshine, each averaged over the past 3, 7, 14 and 30 days; temperature against normal for the date (14 measures) | -0.004 to -0.020. |
| Weekend | -0.004. |
| The most recent result public that morning | -0.006 (445 tests). |
| County results 4 to 10 weeks old | +0.002. |
| The Coalition's creek-mouth result from 5 to 9 days earlier | +0.002 (141 tests). Surfrider's tests scored 0.03 lower. |
| Wave height at a buoy off San Francisco: average over 24 hours; highest in 72 hours; average counting only swell from the west and north-west | -0.002, -0.005 and -0.002 (411 tests; the buoy was out of service for the rest). These are offshore measures. No record of wave height at the beach itself was used. |
| In place of the reconstructed rain: a volunteer gauge; an automated gauge; rain counted hour by hour | On the county's tests only. Volunteer gauge 0.710 against 0.726. Automated gauge 0.709 against 0.709, on the 210 tests it covers. Hourly rain 0.722 against 0.726. |

*Table C1. Single measures tested. Figures with a sign are changes in the cross-validated ranking score against the two-input model on the same tests (all 448 unless stated). A measure needed +0.01 to be adopted; none reached it. "A finding" is defined in Appendix C. All 38 tests are listed in the repository's `docs/inputs-tried.md`.*

Only two inputs remain because each extra input gives a model another way to match the past by luck. Cross-validation exposes that: an input has to help on years the model has not seen, and so far only rain and ground wetness have.

The score is unlikely to be luck. Shuffling the results among the days 500 times never produced a score above 0.57, against the real 0.71. A model with rain alone scored 0.56 on hidden years, and one with ground wetness alone 0.63. (Table 3's 0.59 is for the raw rain total, with nothing refitted.)

Ground wetness and the time of year carry much of the same information. To mark the dry season, the automatic selection picked the time of year and not ground wetness. Set side by side, ground wetness did better on hidden years (Table C1), and adding the time of year to it did not help (0.693). A likely reason is that the ground index follows each year's actual rainy season, whether the rains come early or late, and registers storms out of season, which a calendar cannot.

With both in the equation, the weight on ground wetness shrinks from -1.23 to -0.95, and its 90% uncertainty range (-1.74 to -0.28) still excludes zero. What ground wetness captures beyond the season is not settled.

The tide appears to affect results, but it cannot be a forecast input. A daily forecast covers a day in which the tide passes through most of its range, so the tide at a given moment is not a candidate input. (The two tide measures that describe a whole day are in Table C1.) A separate question is whether the tide at the moment of sampling affects the result. With rain and ground wetness accounted for, tests taken at a higher predicted tide failed less often: the weight on tide height was -0.45 per metre (90% range -0.78 to -0.13, on the 438 tests with a usable sampling time). If a sample taken at a low tide of 0.3 m had a 70% chance of failing, a sample on the same day at a high tide of 1.5 m would have about 57%. Scored as if they were inputs, height and direction changed the ranking score by +0.005, and the tide sorted into four states (low, mid-incoming, high, mid-outgoing) by -0.006.

The effect was not the same in the two groups. In Surfrider's tests, taken at all hours of the day, the weight was -0.78 (-1.37 to -0.25). In the county's, taken mostly in mid-morning, it was -0.13 (-0.58 to 0.32), which cannot be told from zero, and the difference between the groups is larger than chance would explain. The weight was negative in each of the five years, and on dry and rainy days alike. Whether the tide was rising or falling at the time made no difference that could be told from chance, in either group. The effect of height was not steady across the range. With Surfrider's tests divided into quarters by tide height, the lowest quarter failed more often than the model expected (69% against 57%) and the highest quarter less often (56% against 72%), with little pattern between. Two things could lie behind the difference between the groups, and this record cannot choose between them: the county samples within a narrow band of hours, so its tests may vary too little to show the effect; or Surfrider may sample nearer the creek's outflow, where the tide changes how much creek water is in the sample (Appendix F). Some of Surfrider's recorded sampling times are doubtful (Section 4.4). The tide probably matters at this spot; how much, and why it shows in one group's tests more than the other's, is not settled.

The hour at which a sample is taken is not known in advance either. Scored in the same way, it changed the ranking score by -0.004, and by -0.007 together with the weekend term; its weight could not be told from zero.

The most recent result that was public on a test morning did not improve the forecast, nor did older county results (Table C1). Recent results are shown beside the forecast on the website. They are not an input.

The Coalition's creek results were tested in the one form that could serve a forecast. A creek result could inform a forecast only if it is public beforehand, so the test used the Coalition's creek-mouth count from 5 to 9 days earlier. It did not improve the forecast (Table C1), and its weight could not be told from zero (0.32, 90% range -0.24 to 0.96). The creek count on the same morning as an ocean test cannot be a forecast input, because it is not known until afterwards; what it shows about the ocean is in Appendix F. The Coalition's record covers about two and a half years, too short to rule out a small effect.

Finer rain data did no better. Rain from two gauges, and rain counted hour by hour, did no better than the reconstructed daily rain when tried on the county's tests. The gauges and the reconstruction can disagree sharply on single storms: before the test of 25 November 2024, the volunteer gauge recorded 93.5 mm and the reconstruction 14.4 mm.

Nor did it help to know which day the rain fell. The model adds up rain over three days. With each day's rain given its own weight, the test day's was largest (0.61, against 0.44 for the day before and 0.31 for two days before), but the three could not be told apart, and the score was no better (0.705 against 0.708).

### C.3 Leads for a better forecast

The leads below are suggestions for anyone who wants to improve forecasting at this beach. None has yet earned a place in the model; each might, with more data or a better measurement.

| Lead | What the record shows so far | What would help |
|---|---|---|
| The tide | Tests at a higher tide failed less often, clearly in Surfrider's tests and not in the county's (C.2). | Samples taken at low and high tide on the same days, with reliable times. If the effect holds, the forecast could be given for a stated hour. |
| Creek water in the ocean sample | The ocean count sat closer to the creek's near low tide (Appendix F). No creek and Surfrider samples exist from the same morning. | Creek-mouth and ocean samples taken on the same mornings at known states of the tide, and a note of exactly where each creek-mouth sample is taken. |
| Sea level above the predicted tide | No gain in the record so far, which holds few days like this winter's. | This winter's results. The next very high tides fall on 23 to 25 December and 21 to 22 January. |
| Sunshine, sea temperature and waves | Rarely or never picked by the automatic selection. | The daily log records all three, in a winter outside the fitted record. |
| Groundwater and creek flow | The ground index is built from rain alone. No current public record from a well or flow gauge in the valley was found. | A measured record of groundwater or of the creek's level would replace the stand-in, and could separate the several things that happen together in the dry season. |
| The first storms after a dry spell | With light rain, tests failed far more often on dry ground than on wet (Appendix B). All thirteen fitted tests with heavier rain on fairly dry ground failed. | More tests in those conditions, and a term for rain and dry ground acting together. |
| The worst days | The model ranks "far over" days (0.76) using an equation built to predict "fail". | An equation fitted directly to far-over results. |
| Days ahead | Not yet measured. | The daily log records each forecast as it was issued, up to six days ahead, beside the weather forecast it relied on. |
| Station 7, and other beaches | Station 7 has eight failures in the records used here (Section 4.2). | More tests at station 7, and the same method applied to other beaches with public records. |

*Table C2. Leads for a better forecast.*

## Appendix D. The tests in detail

*In plain terms: year by year, the model's chances were close to what happened. One model served both the county's and Surfrider's tests. No model tested here, including those built by the published procedure, met the published pass mark for a yes-or-no warning.*

### D.1 Year by year, and forward in time

Calibration asks whether the chances the model states match what happened. Level by level, the model's chances match what happened on hidden years (Table 2 and Figure 3a). Year by year they are close.

| Year | Tests | Failed | Model's average chance |
|---|---|---|---|
| 2022 | 99 | 68% | 66% |
| 2023 | 97 | 63% | 63% |
| 2024 | 89 | 70% | 67% |
| 2025 | 88 | 64% | 65% |
| 2026 (to 19 October) | 75 | 57% | 62% |

*Table D1. Each year predicted from the other four.*

In 2026, tests failed somewhat less often than the model expected. That rests on one partial year. It is worth watching, because this beach has shifted before.

For results far over the standard, the ranking score was 0.76. Forward in time, the scores were 0.68 for "fail" and 0.75 for "far over".

### D.2 One model for two groups' tests

The model is built from the county's and Surfrider's tests together. Whether that was sound was tested before anything else. Three conditions were set in advance, and all three held. On the county's tests, the combined model scored no lower than a model built from the county's tests alone (0.733 against 0.726). On Surfrider's tests, it scored no lower than a model built from Surfrider's alone (0.680 against 0.659). And when the effects of rain and ground wetness were allowed to differ between the groups, neither difference could be told from zero. A term letting Surfrider's tests sit at a different overall level was also indistinguishable from zero (0.30, 90% range -0.04 to 0.64), and the model does as well without it. Combining the groups nearly doubles the tests and narrows the uncertainty of both weights.

Every model ranked Surfrider's tests less well than the county's (0.68 against 0.73). Neither the hour of sampling nor the day of the week improved the ranking of Surfrider's tests, in the combined model or in one built from Surfrider's tests alone.

The Coalition's creek-mouth tests were not added to the tests the model is built from. Of its 118 tests since July 2024, 91% failed. The effect of ground wetness on its results differed from the effect on the other two groups' by more than chance would explain: with the tests divided into thirds from driest ground to wettest, 98%, 97% and 77% of the Coalition's failed, against 79%, 69% and 46% of the county's and Surfrider's.

### D.3 The published pass mark

The benchmark is what Searcy et al. call the "current method": the most recent test result decides whether a warning is posted, until the next result arrives. Their pass mark[^s-636] requires sensitivity above 0.30 and at least 0.10 above the current method's, with specificity above 0.85, on the data a model was built from and again on data kept back. For three models at their two most polluted beaches, Santa Monica Pier and Cowell Beach, the authors eased the specificity requirement: a model had only to match or beat the current method's specificity.[^s-eased] This paper holds its models to the full pass mark.

To see how the published procedure itself performs here, it was run as the study describes, on the county's tests, the kind of record the study used. Two kinds of model were built: stepwise regression, and the study's second route, a logistic regression whose variables are chosen by cross-validation. Each was built with and without recent bacteria results as inputs, and the two-input equation was fitted and scored alongside them. Following the study, each model's cut-off for flagging a day was set to catch as many failures as possible while keeping false alarms under 15% of passing tests. The data were divided between building and testing in the study's ways: at random (75/25, 70/30 and 60/40, 20 times each), and with the last one or two seasons kept back. All of this was done for the study's own scope (April to October, dry days only) and for this paper's (all year), using tests from 2015 to 2026 and from 2022 onward.

No model tested here met the published pass mark, applied in full. The published recipe was run on the county's tests, as described above. The result holds across both scopes, both periods and every way of dividing the data, for the two-input equation and for every model the recipe produced. Table D2 shows the all-year case for 2022 onward.

| Model | Random splits: sensitivity / specificity | 2025-26 kept back: sensitivity / specificity |
|---|---|---|
| Current method (most recent result) | 0.65 / 0.43 | 0.56 / 0.48 |
| Two-input equation | 0.41 / 0.83 | 0.44 / 0.81 |
| Stepwise regression | 0.42 / 0.80 | 0.44 / 0.81 |
| Logistic, variables chosen by cross-validation | 0.42 / 0.74 | 0.58 / 0.67 |
| Stepwise, with recent bacteria results | 0.45 / 0.78 | 0.38 / 0.81 |
| Logistic, with recent bacteria results | 0.40 / 0.74 | 0.69 / 0.64 |

*Table D2. The published recipe on the county's tests at station 5, all year, 2022 onward (243 tests). The left column averages 20 random 75/25 splits.*

The reason lies in the beach's record. With 62% of the county's tests failing, simply repeating the most recent result already catches 65% of failures. The best models catch 40% to 45% of failures and raise false alarms on 17% to 26% of passing tests, above the 15% allowed.

The study's most polluted beaches were in a similar position, which is why its authors eased the specificity requirement there. At Cowell Beach, Santa Cruz, the study's 2017 nowcast for fecal coliform, a different indicator, had a sensitivity of 0.73 and a specificity of 0.67, against 0.64 and 0.73 for the current method, on 26 samples.[^s-t4] In that season it caught more failures than the current method and raised more false alarms. The eased rule was not run here in the study's own way, so this paper does not claim it is met. Table 3 shows where the forecast stands on a similar footing: at "usual" or above it caught 83% of failures against the most recent result's 68%, with slightly fewer false alarms.

## Appendix E. Use of AI tools

*In plain terms: AI models did much of the analysis and drafting under the author's direction. Some results were recomputed independently and some were not. This appendix says which.*

This paper was produced with substantial help from AI models made by Anthropic: chiefly Claude Fable 5.2, with Claude Opus 5.5 and Claude Sonnet 5.5, working through Claude Code and the Claude Science tools. The project's data pipeline was built with earlier versions, Claude Fable 5 and Claude Opus 4.8.

Under the author's direction, the models wrote and ran the analysis code, read and summarised the published method, proposed the model's two inputs, proposed and wrote the tests of further inputs, and drafted and revised the text. The author set the questions, chose the method to follow, decided what the forecast may and may not claim, and reviewed and edited every section. Four of the author's decisions shaped the model: to combine the county's and Surfrider's creek-mouth tests under one limit of 104; to build the model from actual rain and ground conditions and not from the calendar; to set the margin for adopting an input at 0.01 and report smaller real effects as findings; and to leave out the 30 March 2026 entry with negative counts.

AI models can make errors that read as confident, in code and numbers as well as in prose. Three practices are meant to catch them.

- **Tests written down first.** Each test of an input was set down in a note before it was run, with one exception (the test of rain on each day separately, recorded afterwards). The notes were written and run within the same working sessions, so the repository's history does not by itself prove the order.
- **Checks by a separate model.** The tests on the combined record were run by one model (Claude Sonnet 5.5) and their main figures recomputed with separate code by another (Claude Fable 5.2). The two agreed to four decimal places. A separate model also checked outside facts and references.
- **Public code.** The model, its fit and its main test can be regenerated by anyone from the public code and data.

Not everything has been checked. The automatic selection on the combined record, the inputs added after it, the checks on the tide's effect, the wave and groundwater tests, and the checks on the Coalition's creek data (Appendix F) were each run once, by one model. The repository's `docs/inputs-tried.md` marks which tests had a second run. Figures that were not independently recomputed include Table D2, the rain-gauge and hourly-rain rows of Table C1, the rain-error experiment, and the groundwater, warmth and lab-agreement figures. The code for those analyses has not yet been published. The analysis has not been checked by an independent statistician. The author takes responsibility for the content.

## Appendix F. What the data suggest about where the bacteria come from

*In plain terms: this appendix describes what was known in December 2026, and the forecast does not depend on it. Most failed tests came without rain, so some source does not need rain. In dry weather the count rises along one stretch of the creek. The Coalition's genetic tests found a marker of human waste in the creek. That marker did not rise and fall with the bacteria counts, so the counts alone do not show how much human waste is present. No source has been identified.*

One long-standing theory is that leaking private sewer lines in the valley feed the creek. This appendix sets out what the test results can and cannot say about that theory and about other explanations. It draws on the three groups' bacteria counts and on the Coalition's published summaries of its genetic tests. More results will arrive, and the reading given here may change.

### F.1 The problem does not need rain

Of the 448 fitted tests, 331 (74%) came with under 1 mm of rain in the previous three days, and 60% of those failed. Dry days account for 199 of the 289 failures (69%). At the county's creek station, 78 of 119 failed tests since 2022 were on dry days (66%). In the county's ocean record for 2000-2013, about 5% of dry-day tests failed. The estimated effect of rain is about the same across 26 years (Appendix A), so this rise is consistent with a source independent of rain having grown. Whether sampling or laboratory methods changed over those years was not examined here.

### F.2 In dry weather, the count rises along one stretch of the creek

The Coalition samples four places along the creek on the same morning. On dry mornings from July 2024 to November 2026, the typical enterococcus count was 203 at Linda Mar Bridge and 207 at Sanchez Adobe, then 335 at Peralta Bridge and 277 at the creek mouth (Figure F1a). "Typical" here is a geometric mean, an average suited to counts that range over factors of ten. A dry morning has under 1 mm of rain on the day and the two days before.

![Counts along San Pedro Creek in dry weather, and failures at the county's two ocean sampling places](figures/fig_creek_and_ocean.png)

*Figure F1. (a) Typical enterococcus counts in dry weather at the four places where the Linda Mar Water Quality Coalition's volunteers test San Pedro Creek, placed by straight-line distance from the beach. Points are geometric means of 91 to 93 dry mornings from 8 July 2024 to 16 November 2026; bars are 90% uncertainty ranges. Counts are from the copy of the Coalition's results on Surfrider's website. (b) The share of the county's ocean tests that failed at its two sampling places on the same 96 mornings, 8 July 2024 to 14 September 2026 (Table 5). The tests count bacteria. They do not show where the bacteria came from.*

Compared morning by morning, the count at Peralta Bridge was typically 1.6 times the count at Sanchez Adobe (90% range 1.4 to 1.8, on 90 dry mornings). It was the higher of the two on about seven mornings in ten, and the rise appeared in each of the three years.

The same rise shows in E. coli, which the Coalition also counts. California's statewide objectives use E. coli where the water is fresh and enterococcus where it is saltier,[^swrcb] so E. coli is the state's measure for a freshwater creek. On 72 dry mornings since January 2025, E. coli at Peralta Bridge was typically 1.8 times the count at Sanchez Adobe (1.4 to 2.3). The Coalition's spreadsheets and the copy of its results on Surfrider's website agree: 95% of the enterococcus entries and 98% of the E. coli entries are identical, and both sources show the rise.

How the creek reads depends on the measure. On dry mornings, between 73% and 96% of enterococcus counts at the four places were above 104, the ocean limit used in this paper. Between 15% and 39% of E. coli counts were above 320, the level that the state's freshwater objective allows no more than a tenth of a month's samples to exceed.

The rise is consistent, and it is modest: counts at any one place range tenfold or more from week to week. Four sampling places cannot show where between Sanchez Adobe and Peralta Bridge, about a quarter of a mile apart, the count rises, or what enters there. The tests measure concentration, and no flow was measured, so they do not give an amount. The time of day at which each place was sampled was not examined.

The rest of the creek is less steady. Between Linda Mar Bridge and Sanchez Adobe, enterococcus rose in 2026 (1.35 times, 1.03 to 1.76) and E. coli fell in 2025; this year-by-year look was not set down in advance. After 10 mm or more of rain, on about a dozen mornings, enterococcus counts were several times higher at every place and climbed all the way down the creek. The rise in one stretch is a dry-weather pattern.

### F.3 The creek mouth and the ocean beside it

The creek mouth and the ocean beside it move together. On 97 mornings since July 2024, the Coalition sampled its creek-mouth site and the county sampled the ocean at station 5. The two counts rose and fell together. Their rank correlation, which runs from 0 for no link to 1 for a perfect one, was 0.35 (90% uncertainty range 0.16 to 0.50). On the 78 dry mornings alone it was weaker, 0.21 (0.02 to 0.40), and still distinguishable from chance. When the Coalition's creek-mouth count was above its middle value, 67% of station 5 tests failed; when it was below, 48%. The three sites further upstream showed no link with station 5 on dry mornings.

Two cautions apply. Once rain and ground wetness are accounted for, the creek-mouth count adds nothing that can be told from chance on this many mornings. And two counts moving together does not show that one causes the other.

A further look, not set down in advance, gives leads. The link between the creek mouth and the ocean was stronger after rain (0.71 on 19 mornings) and near high tide (0.55) than near low tide (0.29). Near low tide the ocean count was typically about three-quarters of the creek's; otherwise about half. Surfrider's ocean counts, taken on other days, were typically about two-thirds of the Coalition's most recent creek-mouth count, against about half for the county's. These figures fit an ocean sample that holds more creek water at low tide and closer to the outflow. The groups are small and no same-morning samples from Surfrider and the Coalition exist, so these are not results.

### F.4 The Coalition's genetic tests

The Coalition tested creek water for HF183, a genetic marker of a bacterium from the human gut, on eight occasions from July 2025 to May 2026, in dry and wet weather.[^coalition-study] It reports the marker highest at the creek mouth, at 30 to 40 times a risk threshold on 13 and 21 April 2026, and at 3 to 10 times that threshold at Peralta Bridge and Sanchez Adobe in samples from January to May 2026.[^coalition-pcr] It reports no comparable level at Linda Mar Bridge, and markers for other animals either below what the test can detect or small beside the human one.

The threshold, 100 copies per 100 mL, comes from a study of stormwater in Southern California during storms, whose authors write that putting it to use will require many policy considerations.[^lowry] It is used here only as a yardstick.

This paper has not seen the readings themselves. The figures in the rest of this section were read off the Coalition's published chart, so they are approximate, and they cover eight dates.

**Where the marker was found.** It was above the threshold at Sanchez Adobe on every date from January to May 2026. Sanchez Adobe is upstream of the stretch where the bacteria counts rise in dry weather (F.2). On both April dates the marker was at least three times higher at the creek mouth than at Peralta Bridge.

**The marker was low on dry ground and high on wet ground.** On the two dry-season dates, 7 July and 15 September 2025, the marker was at or under the threshold at Sanchez Adobe, Peralta Bridge and the creek mouth. On the five dates from January to May 2026 it was above the threshold at all three. Rain on the day does not account for this. On 18 May 2026 no rain had fallen for three days, and the marker was still about six to eight times the threshold at Sanchez Adobe and the creek mouth.

**The marker and the bacteria counts did not move together.** The Coalition reports this,[^coalition-study] and the seven dates with bacteria counts from the same place and day show it in both directions. On 13 October 2025, after 7 mm of rain, E. coli was at the upper limit of the test at all three places and enterococcus was above 10,000, while the marker was under the threshold at two of them. On 13 April 2026 the marker at the creek mouth was about 30 times the threshold, while E. coli there was 46.

In the forecast, tests fail most often when the ground is driest. On these eight dates the human marker did the opposite. The forecast's dry-ground pattern should therefore not be read as a sign of human waste. Three cautions limit this reading. Eight dates in one year cannot separate wet ground from a change over those months: a source that grew from autumn to spring would look the same. The marker and the bacteria may not last equally long in the creek, which this paper has not examined. And the values were read off a chart.

A related check used the Coalition's full record of creek counts. On 94 mornings at its four places, enterococcus and E. coli rose and fell together closely on mornings with rain (rank correlation 0.78, 90% range 0.62 to 0.88, on 22 mornings) and loosely on dry mornings (0.47, 0.37 to 0.57, on 72). This is one more reason to read a single dry-weather count with care.

### F.5 Why failures are most common on dry ground

Three explanations have been raised. None is established.

**Less water to dilute a steady source.** In summer the creek is fed by groundwater. If a source enters at a steady rate while the supply of clean groundwater falls, a growing share of the creek's water carries it, and counts should climb as the dry season goes on. The bacteria tests show that pattern (Table B1). Any steady source would give it, whatever its origin.

One test bears on dilution directly. If dilution is at work, a week with less groundwater than is normal for that week should bring more failures. No reading of the water table near the creek is public after 2016, so the test used a stand-in: the dry-weather flow of three neighbouring creeks, which through the year rises and falls with the ground index (correlation 0.83). On the 331 dry-day tests, 60% failed when that flow was above normal for the date and 60% when it was below. Added to the model, the measure's weight leaned the way dilution predicts and could not be told from zero (-0.22, 90% range -0.71 to 0.27).

So the test neither confirms dilution nor rules it out. The creeks are down the coast, not San Pedro Creek itself, and the record covers about five years. An earlier comparison in this project pointed the other way; it could be reproduced only roughly for the county's ocean tests and not at all for Surfrider's. The county's creek station was not rechecked.

**Saturated ground.** The Coalition's report also raises the reverse: ground saturated late in the wet season pushing more sewage out of pipes.[^coalition-study] That would show on wet ground. The marker was highest there (F.4), and bacteria tests fail least often there.

**Warmth, and bacteria that persist.** Failures rise in the warm months, but those are also the dry months, so the two are hard to tell apart. Comparing each week with what is normal for the time of year, warmth may matter in the creek and shows no effect at the ocean station. Bacteria that persist in the creek bed, in warm and slow water, would also give more failures late in the dry season. That was not examined here.

### F.6 What this does and does not show

The data indicate that a source independent of rain exists, show one stretch of the creek where dry-weather counts rise, and, in the Coalition's genetic tests, show human waste in the creek on the wetter dates sampled. They do not show what the source is, or that the same source is behind the dry-weather bacteria counts and the human marker.

Leaking sewer lines are one explanation. Temporary encampments of unhoused people lacking sewer infrastructure near the creek are another that has been suggested. This paper has no record of where they were or when, so it cannot test that explanation. The human marker would not separate the two, since both are human sources. Sources that are not human were not examined here: birds and other animals, bacteria that persist in the creek bed or in beach sand, and the opening and closing of the sand bar at the creek mouth.

## References

Arnold BF, Schiff KC, Ercumen A, Benjamin-Chung J, Steele JA, Griffith JF, et al. Acute illness among surfers after exposure to seawater in dry- and wet-weather conditions. Am J Epidemiol 2017;186(7):866-875. https://doi.org/10.1093/aje/kwx019

California Code of Regulations, title 17, § 7958. Bacteriological standards. [Text of the regulation](https://www.law.cornell.edu/regulations/california/17-CCR-7958). The State Water Resources Control Board's beach monitoring programme applies these standards: [technical fact sheet](https://www.waterboards.ca.gov/water_issues/programs/beaches/beach_water_quality/docs/technical-fact-sheet.pdf).

Elahi A, Shumway D, Kowalcyk M, Shrestha A, Caragea D, Caragea C, et al. Machine learning, generalization, and transfer learning for predicting the exceedance of fecal indicator bacteria thresholds at beaches. Environ Sci Technol 2025;59(42):22386-22396. https://doi.org/10.1021/acs.est.5c02835

Hanley JA, McNeil BJ. The meaning and use of the area under a receiver operating characteristic (ROC) curve. Radiology 1982;143(1):29-36. https://doi.org/10.1148/radiology.143.1.7063747

Heal the Bay. Daily beach water quality predictions now online. 13 August 2020. [healthebay.org/nowcast](https://healthebay.org/nowcast/).

Heal the Bay. Beach Report Card, editions [2022-2023](https://healthebay.org/wp-content/uploads/2023/06/Beach-Report-Card-2022-2023.pdf), [2023-2024](https://healthebay.org/wp-content/uploads/2024/07/Beach-Report-2023-2024_screen.pdf), [2024-2025](https://healthebay.org/wp-content/uploads/2025/05/2024-25-BRC-Basics_3_non-embargo.pdf) and [2025-2026](https://healthebay.org/wp-content/uploads/2026/05/Beach-Report-2025-2026_6_screen_optimized.pdf).

Hersbach H, Bell B, Berrisford P, Hirahara S, Horányi A, Muñoz-Sabater J, et al. The ERA5 global reanalysis. Q J R Meteorol Soc 2020;146(730):1999-2049. https://doi.org/10.1002/qj.3803

Linda Mar Water Quality Coalition. San Pedro Creek Watershed Study. 29 May 2026. [smc.surfrider.org](https://smc.surfrider.org/hubfs/San%20Pedro%20Watershed%20Coalition%20(2).pdf).

Linda Mar Water Quality Coalition. PCR testing (web page). Viewed 12 December 2026. [lindamarwaterquality.org/pcr](https://www.lindamarwaterquality.org/pcr).

Lowry SA, Steele JA, Griffith JF, Schiff KC, Boehm AB. Simulated gastrointestinal risk from recreational exposure to Southern California stormwater and relationship to human-associated Bacteroidales marker HF183. Environmental Science: Processes & Impacts. 2025;27:718-728. doi:10.1039/d4em00577e.

NOAA Climate Prediction Center. ENSO diagnostic discussion, 12 November 2026. [cpc.ncep.noaa.gov](https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso_advisory/ensodisc.shtml).

NOAA Integrated Ecosystem Assessment. The California Current marine heatwave tracker, updated 30 October 2026. [integratedecosystemassessment.noaa.gov](https://www.integratedecosystemassessment.noaa.gov/california-current-marine-heatwave-tracker-blobtracker).

NOAA National Ocean Service. Report on record water levels along the California coast, 3 December 2026. [oceanservice.noaa.gov](https://oceanservice.noaa.gov/news/nov26/california-record-water-levels.html).

Searcy RT, Boehm AB. Know before you go: data-driven beach water quality forecasting. Environ Sci Technol 2023;57(46):17930-17939. https://doi.org/10.1021/acs.est.2c05972

Searcy RT, Taggart M, Gold M, Boehm AB. Implementation of an automated beach water quality nowcast system at ten California oceanic beaches. J Environ Manage 2018;223:633-643. https://doi.org/10.1016/j.jenvman.2018.06.058. The study this paper follows; page numbers are the journal's.

State Water Resources Control Board. Part 3 of the Water Quality Control Plan for Inland Surface Waters, Enclosed Bays, and Estuaries of California: Bacteria Provisions and a Water Quality Standards Variance Policy. Adopted 7 August 2018. [waterboards.ca.gov](https://www.waterboards.ca.gov/board_decisions/adopted_orders/resolutions/2018/final_iswebe_bacteria_provisions.pdf).

Surfrider Foundation San Mateo County Chapter. Blue Water Task Force annual reports for [2024](https://smc.surfrider.org/hubfs/SMC%202024.pdf) and [2025](https://smc.surfrider.org/hubfs/SMC%202025.pdf).

Thoe W, Gold M, Griesbach A, Grimmer M, Taggart ML, Boehm AB. Sunny with a chance of gastroenteritis: predicting swimmer risk at California beaches. Environ Sci Technol 2015;49(1):423-431. https://doi.org/10.1021/es504701j

U.S. Environmental Protection Agency, Office of Water. Recreational water quality criteria. EPA 820-F-12-058. 2012. [epa.gov](https://www.epa.gov/wqc/recreational-water-quality-criteria-and-methods)

Zippenfenig P. Open-Meteo.com Weather API [computer software]. Zenodo; 2023. https://doi.org/10.5281/zenodo.7970649. Data licensed under CC BY 4.0.

## Notes

Each note gives the source for the sentence it is attached to, with the page where one applies. Full details of each source are in the references above.

[^htb-reports]: Heal the Bay, Beach Report Card, editions 2022-2023 to 2025-2026.
[^searcy]: Searcy et al., 2018.
[^htb-nowcast]: Heal the Bay, 2020.
[^s-calls]: Searcy et al., 2018, pp. 634, 636, 640.
[^s-built]: Searcy et al., 2018, pp. 635-637.
[^s-t3]: Searcy et al., 2018, Table 3, p. 638.
[^s-636]: Searcy et al., 2018, p. 636.
[^thoe]: Thoe et al., 2015.
[^s-642]: Searcy et al., 2018, p. 642.
[^sb]: Searcy and Boehm, 2023.
[^s-scope]: Searcy et al., 2018, pp. 636-637.
[^epa]: U.S. Environmental Protection Agency, 2012.
[^ccr]: California Code of Regulations, title 17, § 7958.
[^surfrider]: Surfrider Foundation San Mateo County Chapter, annual reports for 2024 and 2025.
[^era5]: Hersbach et al., 2020.
[^openmeteo]: Zippenfenig, 2023.
[^hanley]: Hanley and McNeil, 1982.
[^s-eased]: Searcy et al., 2018, pp. 637, 641.
[^s-t4]: Searcy et al., 2018, Table 4.
[^swrcb]: State Water Resources Control Board, 2018.
[^arnold]: Arnold et al., 2017.
[^cpc]: NOAA Climate Prediction Center, 2026.
[^nos]: NOAA National Ocean Service, 2026.
[^iea]: NOAA Integrated Ecosystem Assessment, 2026.
[^s-641]: Searcy et al., 2018, p. 641.
[^elahi]: Elahi et al., 2025.
[^coalition-study]: Linda Mar Water Quality Coalition, San Pedro Creek Watershed Study, 2026.
[^coalition-pcr]: Linda Mar Water Quality Coalition, PCR testing web page, viewed 12 December 2026.
[^lowry]: Lowry et al., 2025, p. 718.
