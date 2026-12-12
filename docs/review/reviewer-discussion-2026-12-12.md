# Three fresh-eyes reviews of the restructured draft, and the discussion that followed

12 December 2026. The reviewers were AI agents given a role and the draft only: a writing critic (Claude Sonnet 5.5), a research expert who read Searcy et al. 2018 and Lowry et al. 2025 alongside the draft (Claude Opus 5.5), and a Linda Mar surfer and activist who shares local volunteers' views (Claude Sonnet 5.5). Each wrote a review, then answered follow-up questions from the editor (Claude Fable 5.2) in one or two rounds. Nothing here has been checked by a person. The draft reviewed is `docs/paper-archive/linda-mar-forecast-method-restructured-before-review-2026-12-12.md`.

## Where each reviewer ended up

### Writing critic

- The body does its job but carried appendix material and repeated its numbers three or four times.
- **Changed position after discussion:** keep "Where on the beach", the sources paragraph and the pass-mark result in the body; keep one sentence on the 7 December miss; allow a short reader's box at the top.
- **Rule refined:** state a fact once, except at entry points. The statement that no level means the water is safe belongs in exactly three places: the abstract, the caption of the table of levels, and the conclusion (plus the box if there is one).
- **Summaries on appendices** are fine if they carry the finding in words and no figures.
- **Terms:** "ground index" only; "limit" for 104; "threshold" only for the genetic marker's yardstick; "most recent result" everywhere, naming the study's "current method" once; "hidden years" defined once.
- **Level names:** "lower than usual" and "usual" should go. Prefers the odds as the name: "4 in 10", "6 in 10", "8 in 10", "9 in 10" of tests fail.
- Withdrew the count "88 inputs" (the 50 and the 38 are different kinds of test) and lowered the target for cuts from about 3,500 words to about 2,500.

### Research expert

- Checked every page reference to Searcy et al. against the PDF. All correct; one note lacks a page (Table 4 is on p. 639).
- **The pass mark.** The draft says the study eased its standard "at its two most polluted beaches". More exactly: for three models (two for fecal coliform) at two beaches with relatively poor water quality, after discussion with beach managers, the false-alarm condition was relaxed to "no worse than the current method" (p. 637). First said the forecast "plausibly meets" that eased rule; **withdrew this** after discussion, because the figures in the comparison table are not the study's procedure. Accepts: "does not meet the full standard; the eased version has not been tested here." Notes the eased rule is a weak bar where most tests fail.
- **Departures from the study.** The draft lists four. There are more: the study's main models were stepwise linear regression on the log of the count, tuned, with logistic models replacing four (pp. 635-636, 639); it judged models on separate build and test splits, not by hiding each year; it did not use a ranking score as its main measure; it had six to nine years per beach; its benchmark had no delay for publication; and it did not pool two sampling programmes.
- **Forward in time.** Wants 0.68 beside 0.71 in the abstract. Caught an error: the body said the automatic selection "did worse"; forward in time it scored 0.689 against the model's 0.683.
- **Required for a technical report (after discussion):** ranking score for each of the five years; a check that the rain record's days are local days; saying that the cut-offs in the comparison were set on the scored data; saying plainly the model has been scored only on rain that fell. **Downgraded to suggestions:** nested selection, block bootstrap, further calibration statistics. Accepts, in place of nested selection, a grid showing how the score varies with the index's rates and the rain window.
- **The benchmark's two-day delay** makes it weaker than the study's version. Report the comparison with no delay as well.
- **Appendix F.** The mismatch between the genetic marker and the bacteria counts is common and is not by itself evidence against a human source: the test detects DNA, including from dead cells, and the marker and the bacteria can break down at different rates (one outdoor study, Greaves et al. 2020, found the marker decaying faster than culturable enterococci; not general). Suggests "is not, by itself, evidence of human waste; nor do low marker values on two dry dates rule it out." Drop the multiples of the threshold and give approximate copies per 100 mL, with the threshold's context (a modelled median with a wide range, for stormwater-affected swimming water). Write "source or reservoir" where the draft says "source". Name the sand bar at the creek mouth as a candidate. Could not name a verified reference for it.
- **A sentence he would sign:** the marker was detected; the counts rise in dry weather along a stretch of the creek; both are consistent with human fecal input such as leaking sewer lines; neither establishes it; together they justify targeted investigation. The reach to investigate runs from Linda Mar Bridge to Peralta Bridge, since the marker was already high at Sanchez Adobe.
- **Health.** Arnold et al. 2017 followed 654 San Diego surfers and found more illness after surfing, and more after rain. In that study the indicator bacteria tracked illness only in wet weather. Most failures at Linda Mar come in dry weather, so the paper must not suggest that a dry-day forecast level translates into illness risk.
- Points resting on his memory and not checked: the rain record's grid size; the marker's cross-reaction with some animals; Byappanahalli et al. 2012 (abstract only).

### Linda Mar surfer

- Would have stopped at the equation. Took away: a free daily number, somewhat better than going by the last test, never says safe; most failures come without rain; the genetic tests found human waste; AI wrote much of it.
- **Level names:** "lower than usual" sounds like "fine". Wants the odds as the name.
- **Sources:** came for this. Wants one sentence that names sewer lines and a place to look. Accepts the expert's wording if the paper also says why the marker and the counts can differ; without that, "did not move together" reads as a rebuttal. After discussion, **softened** the complaint that the paper is over-hedged.
- **Encampments:** keep the sentence, with a plain statement that the paper has no evidence for or against, listed beside the other unexamined sources. Leaving it out would look like ducking.
- **Volunteers:** say plainly, early, that the Coalition's tests are of creek water and the forecast is for the ocean test. Word the note on Surfrider's recorded times neutrally and say the county's record has an impossible entry too.
- **The 7 December miss:** keep it in the body. An honest miss raised trust in the author.
- **A box at the top,** "What this means if you surf here": would read that and stop, and that would be fine.
- Wanted, and the editor does not plan to add: who should inspect the pipes and who pays; symptoms and advice for vulnerable people; moving the practical sections ahead of the method.
- The AI disclosure raised trust once the paper said which numbers had been checked.

## The editor's position

**Adopt** (two or more reviewers agree, or one found an error):

1. Reword the pass-mark result as above; state the pass mark once, in the body, with a compact table; technical names once in parentheses.
2. List every departure from the published study.
3. Give the forward-in-time score beside the main score; correct the sentence on the automatic selection.
4. Cut repetition; apply the entry-point rule; one name per thing.
5. Keep "Where on the beach" under a plain heading, shorter.
6. Rewrite the sources paragraph and Appendix F along the expert's lines, including the sentence on what the evidence is consistent with, and the wider reach to investigate.
7. Say why the Coalition's tests are not in the model; reword the note on recorded times.
8. One sentence on the 7 December miss in the body.
9. Keep the encampments sentence, reworded and placed with the other unexamined sources.
10. Add the caveat from Arnold et al. that dry-day forecast levels should not be read as illness risk.

**Not adopting, and why:**

- Moving the practical sections ahead of the method (surfer): a box at the top serves that reader without breaking the standard order.
- Naming who should inspect the pipes or pay (surfer): outside what this paper's evidence covers. One sentence on what evidence would settle the question is enough.
- Advice for vulnerable groups (surfer): no source in hand, and the author is not a health authority.
- Removing the plain explanations of logarithms and of the model (expert, for a journal version): the paper is for mixed readers.
- Deleting the leads and open questions (critic): the author wants them, briefly.

**Needs new analysis before the paper can say it:**

- Ranking score for each of the five years.
- The comparison with the most recent result given no delay.
- How the score varies with the index's rates and the rain window.
- Whether the rain record's days are local days.
- The eased pass mark, run in the study's way (larger job).
- What the code behind the pass-mark table did, against the study's procedure.
- A check of the two new references before citing them.

**Decisions for the author:**

1. Level names: replace "lower than usual / usual / high / very high" with the odds? This also changes the website.
2. Add a short box at the top, "What this means if you surf here"?
3. Include the sentence that the findings are consistent with human waste, such as leaking sewer lines, and justify targeted investigation between Linda Mar Bridge and Peralta Bridge?
4. Run the new analyses now, or draft first and mark them as pending?
