# World Cup 2026 Prediction Engine

[![CI](https://github.com/Arnol-P-S/wc2026-prediction-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/Arnol-P-S/wc2026-prediction-engine/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)

Match forecasting for the 2026 FIFA World Cup. Elo ratings feed a Dixon-Coles corrected
Poisson score grid, blended with de-vigged bookmaker odds, picking the scoreline that
maximises expected points.

It ran live for all 104 matches. Every result, pick, odds line and calibration score is in
this repository, so the numbers below reproduce from a clean checkout in seconds.

## Results

| Metric | Result |
| --- | --- |
| Total points | **1490** over 104 matches (14.3 per match) |
| Correct results | 65 / 104 (62.5%) |
| Exact scorelines | 10 / 65 (15.4% conversion) |
| Goalscorer named | 44 / 104 (42.3%) |
| Knockout finish called | 20 / 32 (62.5%) |
| Mean RPS | **0.140** |
| Mean Brier | 0.458 |

Scoring: 30 for an exact score, 10 for the result, 10 for naming any goalscorer, 10 for
calling how a knockout tie finished.

> **On that RPS.** 0.140 looks strong against the 0.19 to 0.21 published models report,
> but the comparison does not hold. Those come from domestic leagues where teams are
> closely matched. A World Cup group stage has fixtures like Spain against Cape Verde, and
> calling a heavy mismatch right is cheap. The fair reading is that the engine was well
> calibrated on this fixture list, not that it beats a league model.

## Quick start

```bash
pip install -e ".[dev]"

wc2026 predict     # every fixture and the projected bracket
wc2026 grade       # score picks against results, with RPS, Brier and log loss
wc2026 workbook    # build the multi-sheet Excel workbook
wc2026 refresh     # pull live Elo ratings from eloratings.net
pytest             # 938 tests, about a second
```

Requires Python 3.11+. The only runtime dependency is `openpyxl`, and only for the
workbook. The forecasting code is standard library.

## How it works

The method lives in one pure file, [`src/wc2026/model.py`](src/wc2026/model.py), which
imports nothing from the dataset and can be read top to bottom.

| Step | What happens |
| --- | --- |
| **1. Elo to goal rates** | Win expectancy from the Elo gap, 400-point divisor, +75 for a host at home. Expected goals start at 2.45 and rise with the mismatch, capped at 4.4. |
| **2. Style tilts** | Attack and defence multipliers move goals between the sides. Fitted from qualifying, blended with a verified 2021-2025 record. |
| **3. Score grid** | Two Poissons over 0-0 to 8-8, with the Dixon-Coles correction at rho -0.15 lifting the low-scoring cells that independence under-predicts. |
| **4. Market blend** | De-vigged odds blended at 0.70 when two books agreed, 0.45 when one. The goal rates are then **refitted** to the blended result. |
| **5. Draw calibration** | The draw diagonal is multiplied by 1.40 inside the grid, then renormalised. |
| **6. The pick** | Argmax of `20 * P(scoreline) + 10 * P(result)`. Knockouts score on who advances, so draws are discounted to a quarter. |

Two details carry most of the weight. **Refitting** the goal rates instead of rescaling
buckets keeps scorelines coherent with results; rescaling once produced a grid whose most
likely scoreline pointed at the opposite team from its own bucket. **Inflating the
diagonal** rather than the draw bucket is self-limiting, since a heavy favourite holds
little draw mass and barely moves, which removed the need for the cap the old approach
required.

Full parameter reference: [docs/model.md](docs/model.md).
What worked and what did not: [docs/retrospective.md](docs/retrospective.md).

## Layout

```
src/wc2026/
  model.py      the method, pure, no dataset imports
  predict.py    fixture to prediction
  scorers.py    ranked goalscorer candidates
  bracket.py    group tables and the knockout run
  grading.py    points plus RPS, Brier, log loss
  report.py     console output and CSV export
  elo.py        live rating refresh
  cli.py        the wc2026 command
  excel/        the multi-sheet workbook
  dataset/      the frozen tournament data, ten modules by subject
tests/          938 tests: unit, dataset integrity, season regression
research/       85 dossiers: per-match odds, form, injuries, sources
results/        the graded season, committed
docs/           model reference and retrospective
```

`dataset/` imports nothing from the engine, so it can be inspected or swapped on its own.
Two rules governed what entered it: a result needed kickoff passed on the UTC clock plus
two independent sources, and an odds line counted as verified only when two independent
books agreed after de-vigging.

## Limitations

- **One tournament.** 104 matches is enough to show calibration, nowhere near enough to
  rank this against other models.
- **The market does the heavy lifting.** Remove the odds blend and accuracy drops sharply.
  This follows a sharp market well; it does not beat one.
- **Goalscorer picks miss defenders.** The pool is strikers, set-piece threats, penalty
  takers and one midfielder. A centre-back on a corner cannot be caught.
- **Deliberately excluded:** negative binomial and Conway-Maxwell-Poisson counts,
  bivariate Poisson, learned ratings, post-hoc calibration. Each would overfit at this
  sample size. Reasoning in [docs/model.md](docs/model.md).

## License

MIT, see [LICENSE](LICENSE).

Ratings from [eloratings.net](https://www.eloratings.net/), rankings from FIFA, results
and squads cross-checked against ESPN, FIFA and Wikipedia, odds from publicly posted
bookmaker lines. Per-source URLs in [research/sources.md](research/sources.md).
