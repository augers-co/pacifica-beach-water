# How an input is judged

Set 11 December 2026. This applies to every test of an input for the model.

## The two outcomes

**Adopted into the model.** An input is adopted if, on the same tests, the
hidden-year ranking score for "fail" is at least 0.01 higher with it than
without it, and no more than 0.01 lower on the county's tests or on
Surfrider's tests taken separately. The same bar applies however many terms
the input adds.

**Reported as a finding.** An input that is not adopted is still reported as a
finding if the 90% range of its weight excludes zero and it does not lower the
score. It describes something about the water without changing the forecast.

Everything else is reported as a null result.

With each result, the number of inputs tried so far is reported, so that a
reader can judge how likely a lucky pass is.

## Why 0.01

A check on the 438 pooled tests that have a tide: meaningless inputs were
added to the model 600 times each (real tide heights shuffled across tests, or
random numbers) and the change in the score recorded.

| Meaningless inputs added | Typical change | Reached +0.01 | Reached +0.015 | Reached +0.02 |
|---|---|---|---|---|
| One | -0.002 | 0.8% | 0.2% | 0.2% |
| Two | -0.004 | 1.2% | 0.3% | 0.2% |
| Three | -0.006 | 1.7% | 0.8% | 0.3% |

A gain of 0.01 is rarely reached by chance in a single test. Across a few
dozen inputs a lucky pass becomes likely, which is why the count of inputs
tried is reported.

## What the bar cannot do

With 448 tests, a small real effect usually fails it. In a simulation in which
the fitted effect of tide height was exactly true, the typical gain was 0.005;
it reached 0.01 in 26% of runs. The measured gain for tide height and
direction, 0.005, has a 90% range of -0.008 to +0.019. The second outcome
above exists for effects like this.

Small gains did not add up for the inputs tested: tide height alone +0.004,
the highest predicted high water alone +0.004, both together +0.003. The two
describe much the same thing.

## Results so far under this rule (pooled tests, 448)

Tests of a single input against the model as it stands: 38 (29 added to the
model, 4 put in place of one of its inputs, 5 that describe the moment of
sampling), besides the automatic selection from 50 candidates. Every one is
listed with its result in `docs/inputs-tried.md`, which is where this count
comes from. Adopted: none. Findings:

- Tide height at sampling: -0.45 per metre (-0.78 to -0.13); score +0.004. On
  checking, the effect is clear in Surfrider's tests (-0.78, -1.37 to -0.25)
  and cannot be told from zero in the county's (-0.13, -0.58 to +0.32); see
  the follow-up in `pooled-reruns.md`. The highest predicted high water in the
  24 hours before (-1.22 per metre, -2.10 to -0.36) and a falling tide at
  09:00 (0.46, 0.09 to 0.85) point the same way and are treated as part of
  the same finding, not as separate ones.
- Gauge rain on the previous day: 0.23 (0.00 to 0.48); score +0.003.
