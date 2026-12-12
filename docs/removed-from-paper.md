# Passages taken out of the paper

Kept here so that nothing is lost. Each was removed on the date shown, at the
author's direction, to shorten the paper or because the detail belongs in the
repository.

## 11 December 2026: when results appeared (Section 2)

The paper keeps a short version. The full passage was:

> **When results appeared, as observed for this paper.** On 9 December 2026,
> the newest county result for this beach in the state's database was from 19
> October. The county's weekly results tables are in a public folder linked
> from its Beach Data Map. For the files examined, the date on the file was
> usually two or three days after sampling, and in some cases a week or more
> after. On Surfrider's website, the recorded publication time for creek-mouth
> results was a median of 2.7 days after sampling in 2026, and 18 and 10 days
> in 2024 and 2025. That field may reflect a later edit to an entry and not
> its first posting. No figure was established for the Coalition's results.
>
> On the 27 sampling days found in both the county's tables and the state's
> database, the station 5 numbers matched on 26; on the other, the county's
> table held the state's numbers for the previous week under a new date.
> Results from those tables are treated as provisional until the state's
> database confirms them.

## 11 December 2026: how often the automatic selection picked each input (Table 5)

The paper now gives only the change in score for each measure. The counts of
how often each candidate was picked are in
`docs/review/pooled_selection_inputs.csv`. The rows removed were:

| Candidate input | What happened |
|---|---|
| Air temperature, wave height, wave power, swell direction | Never chosen by the automatic selection, in any round. |
| Sunshine, wave period, sea temperature | Chosen in 1 or 2 of 5 rounds, by one of the two methods. |
| Time of year | Chosen in 4 or 5 of 5 rounds. |
| Rain measured at a gauge on the previous day | Chosen in 4 or 5 of 5 rounds. |
| Whether the tide was dropping through mid-morning | Chosen in 3 of 5 rounds. |

## 11 December 2026: version statements (Abstract, Sections 5.5 and 6)

> This is version 0.1. Each version is left unchanged while it is being
> tested, every forecast is logged before the result is known, and the data,
> the model and its main test are public so that others can check it and
> improve it.
