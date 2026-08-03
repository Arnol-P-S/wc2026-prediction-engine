# World Cup 2026 Prediction Engine

[![CI](https://github.com/Arnol-P-S/wc2026-prediction-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/Arnol-P-S/wc2026-prediction-engine/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

A match forecasting engine for the 2026 FIFA World Cup. Elo ratings feed a Poisson
score grid with a Dixon-Coles low-score correction, the grid is blended with de-vigged
bookmaker probabilities, and the pick is whichever scoreline maximises expected points
under a specific prediction game's scoring rules.

It ran live for all 104 matches of the tournament. Every result, every submitted pick,
every odds line and every calibration score is in this repository, so the numbers below
can be reproduced from a clean checkout in about ten seconds.

## Results

```
$ wc2026 grade
Total points: 1490 over 104 matches (14.3 per match).
Mean RPS: 0.140 | Mean Brier: 0.458 | Mean log loss: 0.777
```

| Metric | Result | Notes |
| --- | --- | --- |
| Total points | 1490 | 30 exact, 10 result, 10 scorer, 10 knockout finish |
| Correct results | 65 / 104 (62.5%) | includes the exact scores |
| Exact scorelines | 10 / 65 (15.4%) | conversion given the result was right |
| Goalscorer named | 44 / 104 (42.3%) | any player on the scoresheet counts |
| Knockout finish | 20 / 32 (62.5%) | normal time, extra time or penalties |
| Mean RPS | 0.140 | ranked probability score, lower is better |

Points break down as 10 exact scores worth 300, another 55 correct results worth 550,
44 goalscorer hits worth 440, and 20 knockout finish calls worth 200.

**On that RPS number.** Ranked probability score is the standard ordinal metric for
football forecasting (Constantinou and Fenton, 2012), and 0.140 looks strong against the
0.19 to 0.21 that published models typically report. That comparison does not hold.
Published figures come from domestic leagues, where teams are closely matched and most
games are genuinely uncertain. A World Cup group stage contains fixtures like Spain
against Cape Verde. Calling a heavy mismatch correctly is cheap. The honest reading is
that the engine was well calibrated on this fixture list, not that it would beat a league
model on a league.

The other honest caveat is that a large share of the accuracy is bought, not earned. The
market blend is the single biggest input, and where the odds were fresh and confirmed
against two books the engine scored far better than where they were stale. That gap is
covered in [docs/retrospective.md](docs/retrospective.md).

## How it works

The whole method lives in [`src/wc2026/model.py`](src/wc2026/model.py), which is pure
Python with no dataset imports, so you can read it top to bottom without chasing state.

1. **Elo to goal rates.** An Elo difference gives a win expectancy through the usual
   logistic with a 400-point divisor. Host nations get 75 Elo points when they play at
   home. Expected goals start at 2.45 and rise with the mismatch, capped at 4.4, because
   a rout produces more goals than a tight game. That total splits between the two sides
   by expectancy.

2. **Style tilts.** A rating says how likely a team is to win. It does not say how the
   team gets there. Attack and defence multipliers, fitted from qualifying form and
   blended with a verified 2021-2025 competitive record, move goals between the two sides.
   With a bookmaker total already in play, only the split moves.

3. **Score grid.** Two independent Poissons give every scoreline from 0-0 to 8-8. Real
   football produces more 0-0 and 1-1 draws than independence predicts, so the Dixon-Coles
   correction reweights those four low-scoring cells with rho at -0.15.

4. **Market blend.** Bookmaker 1X2 odds are de-vigged into probabilities and blended in at
   0.70 where two independent books agreed, 0.45 where only one line was available. The
   blend then **refits the goal rates** to the blended result rather than rescaling buckets
   of the old grid. That distinction matters: rescaling a bucket leaves the scorelines
   inside it untouched, and it once produced a grid whose most likely scoreline pointed at
   the opposite team from the bucket it sat in.

5. **Draw calibration.** Draw scorelines on the diagonal get multiplied by 1.40 and the
   grid is renormalised. An earlier version multiplied the draw *bucket* after the fact,
   which was incoherent and needed a hard cap to stop it flipping favourites. Inflating
   inside the grid is self-limiting, since a heavy favourite carries little draw mass and
   therefore barely moves.

6. **The pick.** Expected points for a scoreline is `20 * P(scoreline) + 10 * P(result)`,
   and the engine submits the argmax. In a knockout the points are scored on who advances
   rather than the 90-minute result, so the picker maximises the exact-score chance among
   scorelines where the favourite goes through, discounting draws to a quarter because a
   drawn pick needs both a goalless extra time and a correct shootout call.

Full parameter-by-parameter detail is in [docs/model.md](docs/model.md).

## Install and run

```bash
git clone https://github.com/Arnol-P-S/wc2026-prediction-engine.git
cd wc2026-prediction-engine
pip install -e ".[dev]"
```

```bash
wc2026 predict     # every fixture, the projected bracket, writes output/predictions.csv
wc2026 grade       # score picks against results, writes output/calibration.csv
wc2026 workbook    # build the styled multi-sheet Excel workbook
wc2026 refresh     # pull live Elo ratings from eloratings.net into the dataset
pytest             # the full suite, including the season regression lock
```

Only `openpyxl` is required at runtime, and only for the workbook. The forecasting code
itself is standard library.

## Repository layout

```
src/wc2026/
  model.py        the whole method, pure, no dataset imports
  predict.py      fixture to prediction, applying tilts and market weights
  scorers.py      ranked anytime-goalscorer candidates
  bracket.py      group tables, third-place assignment, the knockout run
  grading.py      points plus RPS, Brier and log loss
  report.py       console output and CSV export
  elo.py          live rating refresh
  cli.py          the wc2026 command
  excel/          the multi-sheet workbook
  dataset/        the frozen tournament data, ten modules by subject
tests/            unit, integrity and full-season regression tests
research/         85 markdown dossiers: per-match odds, form, injuries, sources
results/          the season's committed outputs and version history
docs/             model reference and retrospective
```

## The data

`src/wc2026/dataset/` holds everything the engine reads and imports nothing from the
engine, so it can be inspected or swapped on its own. It covers 48 teams, all 72 group
fixtures and 32 knockout ties, de-vigged odds per match, goalscorer pools, per-match
availability overlays for injuries and suspensions, and the submitted picks frozen for
grading.

Two rules governed how anything entered it. A result was recorded only after kickoff had
passed on the UTC clock and two independent sources confirmed the full-time score. An odds
line was tagged as verified only when two independent books agreed after de-vigging, and
verified lines carry a heavier blend weight than single-source ones.

`research/` keeps the working notes behind those numbers, one file per match, with source
URLs. Nothing in the code reads it. It is there so a reader can check where a figure came
from.

## Limitations

- **The sample is one tournament.** 104 matches is enough to say the engine was calibrated
  and nowhere near enough to rank it against other models.
- **The market does the heavy lifting.** Remove the odds blend and accuracy drops sharply.
  This is a well-engineered market-following model, not an independent edge over the market.
- **Goalscorer picks miss defenders.** The pool is built from strikers, set-piece threats,
  penalty takers and one scoring midfielder. A centre-back on a corner or an own goal
  cannot be caught, and that was the recurring miss.
- **Deliberately not added:** negative binomial or Conway-Maxwell-Poisson counts,
  bivariate Poisson, machine-learned ratings, and post-hoc probability calibration. Each
  was considered and rejected as overfitting at this sample size. The reasoning is in
  [docs/model.md](docs/model.md).

## License

MIT. See [LICENSE](LICENSE).

Ratings from [eloratings.net](https://www.eloratings.net/), rankings from FIFA, results
and squads cross-checked against ESPN, FIFA and Wikipedia. Odds were collected from
publicly posted bookmaker lines. Per-source URLs are in
[research/sources.md](research/sources.md).
