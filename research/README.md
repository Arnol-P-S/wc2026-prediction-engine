# Research notes

The working notes behind the numbers in `src/wc2026/dataset/`. No code reads any of this.
It is here so a reader can check where a figure came from.

## Layout

| Path | Contents |
| --- | --- |
| `matches/mNN-<home>-vs-<away>.md` | one dossier per match: odds, form, injuries, head to head, the prediction lean, and the result once played |
| `matches/knockout-stage-plan.md` | how knockout ties were researched once pairings confirmed |
| `schedule-results.md` | all 72 group fixtures with dates and venues, results and scorers, the knockout bracket |
| `team-ratings.md` | Elo, FIFA rank and points, bookmaker outright odds for all 48 teams |
| `scorers-injuries.md` | primary scorer, penalty taker, backup and injury notes per team |
| `set-piece-takers.md` | set-piece and aerial goal threat, penalty and corner takers per team |
| `team-form.md` | warm-up results, qualifying form, tactical notes |
| `odds-markets.md` | the odds collection log and its provenance |
| `qualifying-stats.md` | qualifying goals for and against, and how the style tilts were fitted |
| `history/team-history-5yr.md` | verified 2021-2025 competitive team records |
| `history/player-scoring-5yr.md` | verified international goals per game per player |
| `match-analysis-xg.md` | expected goals and a variance-versus-model-error verdict for the early matches |
| `predictions-snapshot.md` | the original pre-tournament baseline, kept for comparison |
| `sources.md` | every primary source URL |

## How anything got in here

Two rules governed the whole process.

A result was recorded only after kickoff had passed on the UTC clock and two independent
sources confirmed the full-time score. Live scores pages render prediction cards and result
cards almost identically, and a mis-recorded result silently corrupts every downstream
group projection.

An odds line was tagged verified only when two independent books agreed after the margin
was removed. Verified lines carry a blend weight of 0.70 in the model and single-source
lines carry 0.45.

The `match-analysis-xg.md` file covers the early matches only. It was a diagnostic exercise
during the group stage rather than a maintained record, and it is kept because the
conclusions fed into the calibration decisions in `docs/model.md`.
