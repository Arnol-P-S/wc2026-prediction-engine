# Retrospective: what the 104 matches actually taught

Every figure here is computed from [`results/calibration.csv`](../results/calibration.csv),
which is the graded record of all 104 matches. You can reproduce any of them with
`wc2026 grade` or by reading the CSV directly.

## Headline

| | Points | Matches | Per match |
| --- | --- | --- | --- |
| Group stage (M1-72) | 810 | 72 | 11.2 |
| Knockout (M73-104) | 680 | 32 | 21.2 |
| **Whole tournament** | **1490** | **104** | **14.3** |

The knockout rate is not twice as good as the group rate. Knockout ties carry a fourth
award, the finish-time call, that group matches do not have, so part of that gap is
structural rather than skill.

## The odds pipeline was worth more than the model

The first 12 graded matches scored 10.0 points per match. The remaining 92 scored 14.9.

Those first matches ran on placeholder odds that had not been de-vigged against two
independent books, because the pipeline was not finished when the tournament started. That
is the largest single lesson in this repository, and it is an engineering lesson rather
than a modelling one. **Verify the odds pipeline end to end before match one, not during
week one.** No amount of model tuning recovered the gap.

The blend weights encode the same finding at match level. Lines confirmed against two
books carry 0.70; single-source lines carry 0.45.

## Trusting the engine beat overriding it

The engine's line was overridden by hand in a number of matches where a judgement call
felt better than the calibrated number. Across the season those overrides cost points on
balance rather than winning them.

The rule that came out of it: the model picks the result, and judgement may shade the
scoreline **inside** that result, but never the winner and never the finish type. Team
news is the one exception, and that is exactly why `LINEUP_OUT`, `SUSPENDED`, `LINEUP_IN`
and `DEFENSE_ADJUST` exist. Real information about who is playing belongs in the dataset,
where the model can price it. A feeling does not.

## Modal clean-sheet scorelines were correct

The engine favours clean-sheet scorelines like 2-0 and 1-0 over their both-teams-score
siblings like 2-1. That looks timid, and it draws criticism, so it was tested directly:
swapping every pick for its both-teams-score sibling across all 104 matches loses points.

The exact-score conversion rate was 10 correct out of 65 matches where the result was
right, or 15.4%. That is close to the ceiling for this method. Another forecaster with more exact
scores over a single tournament is more likely to have been lucky than to have a better
scoreline policy, and chasing that with a policy change is how you lose points.

## Picks that were reliably bad

| Pick | Used | Exact hits | What happened |
| --- | --- | --- | --- |
| 3-0 | 5 | 1 | three of the five finished 0-0 |
| "No Goal Scorers" | 3 | 0 | the goalless game never arrived |
| Draw scoreline | 19 | 1 | result right in only 7 of 19 |

3-0 is a trap. It requires a rout **and** a clean sheet, and the matches that look like
routs are often the ones where a defensive side parks in and holds. Predicting 0-0 for the
goalscorer award is worse: it needs a specific rare event, and it forfeits the 10 points a
plain striker pick would usually have taken.

## Finish-time calls

| Call | Used | Correct | Rate |
| --- | --- | --- | --- |
| Normal Time | 22 | 18 | 82% |
| Penalties | 10 | 2 | 20% |

Of the 32 knockout ties, 23 finished in normal time, 5 in extra time and 4 on penalties.
Normal time is the highest-expected-value call on almost any tie, and the numbers say so
loudly. Penalties are only worth calling when the pick is itself a draw, where the exact
score and the finish award land together or not at all.

## The goalscorer blind spot

44 of 104 goalscorer picks landed, and the misses cluster in one place. The pool is built
from strikers, set-piece threats, penalty takers and one scoring midfielder. A centre-back
arriving on a corner, a full-back, or an own goal cannot be caught by construction.

Adding the set-piece threat and the penalty-taker slots closed part of it, after a match
where both goals came from midfielders outside the original four-name shortlist. The rest
is a genuine limit of a shortlist approach, not a bug to fix.

## Differentials are an early-tournament tool

Contrarian picks only pay while there is enough tournament left for variance to work. Late
on, a 30,000-run Monte Carlo over the remaining fixtures put every strategy, including
maximum variance, at the same place. Once the matches run out, a deficit is arithmetic
rather than a gamble that has not paid off yet. Take the differential early or not at all.

The `Differential (vs crowd)` column in the workbook exists to make that call visible. It
reads the crowd and does not change the model.

## Process rules that earned their place

- **Two independent sources plus a passed kickoff, or it is not a result.** Prediction
  cards on a live scores page look almost identical to result cards, and a mis-recorded
  result silently corrupts every downstream group projection.
- **Never hand-edit the generated workbook.** It regenerates from the dataset on every
  run. Decisions go in the dataset.
- **Version every build.** Each workbook build stamps a version, archives the previous
  file and appends a row to a manifest. That manifest is in
  [`results/workbook-versions.csv`](../results/workbook-versions.csv) and doubles as a
  points-over-time record across 54 builds.
- **Check the yellow-card wipe rules.** Single bookings clear after the group stage and
  again after the quarter-finals, so a suspension you expect may not exist and one you do
  not expect may.

## If this were run again

1. Have de-vigged odds flowing and verified against two books before the opening match.
2. Keep the engine as the thing that submits. Put real information into the dataset rather
   than into the pick.
3. Leave the draw inflation and the scoreline policy alone unless a much larger sample
   says otherwise. Both were tested against counterfactuals and both held.
4. Accept the goalscorer ceiling. The shortlist cannot see a centre-back on a corner, and
   widening it until it can would cost more than it gains.
