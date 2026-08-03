# Contributing

## Branching model

The repository follows a GitFlow layout.

```
main        release-ready only. Tagged. Never committed to directly.
develop     integration branch. Feature branches merge here first.
feature/*   one branch per unit of work, cut from develop, merged back by PR.
```

Work goes `feature/*` into `develop` by pull request, and `develop` into `main` by a
release pull request that gets tagged.

```bash
git checkout develop && git pull
git checkout -b feature/my-change
# work, commit
git push -u origin feature/my-change
gh pr create --base develop
```

## Before you open a pull request

```bash
ruff check src tests
ruff format src tests
pytest
```

All three must be clean. CI runs the same checks on Python 3.11, 3.12 and 3.13, plus one
extra step described below.

## The regression lock

`tests/test_regression.py` asserts the published season results exactly: 1490 points over
104 matches, mean RPS 0.140, mean Brier 0.458. CI additionally re-runs `wc2026 grade` and
greps for those numbers.

If your change moves them, that is not automatically a failure, but it is never something
to fix by editing the expected values. Say in the pull request what moved, by how much,
and why the new numbers are better. A model change that improves calibration should show
the improvement in the metrics; a refactor should move nothing at all.

## Where things belong

- **`src/wc2026/model.py`** is pure. It imports nothing from the dataset and holds no
  tournament state. Keep it that way, since it is the only file a reader needs in order to
  understand the method.
- **`src/wc2026/dataset/`** is data, not logic. It imports nothing from the engine.
- **New match information** goes in the dataset, never inline in a prediction. Injuries and
  suspensions belong in `LINEUP_OUT` and `SUSPENDED`, a confirmed absent defender in
  `DEFENSE_ADJUST`, a surprise starter in `LINEUP_IN`.
- **Odds** are stored de-vigged, as probabilities summing to one. Raw bookmaker prices do
  not go in the dataset. Add the match to `VERIFIED_MARKET` only when two independent books
  agreed.

## Style

- Type hints on every function signature. Modern syntax: `list[str]`, `str | None`.
- `from __future__ import annotations` at the top of every module.
- Files stay under 400 lines where practical and 800 at the outside. The dataset modules
  are the exception, since one entry per line is the point.
- Functions stay under 50 lines and nesting under 4 levels.
- Comments explain why, not what. A constant that encodes a judgement call gets a docstring
  saying what evidence set it.
- No em-dashes in prose or comments.

## Adding a model parameter

Any constant that changes a prediction lives in `model.py` with a docstring covering what
it does, what evidence set its value, and what it replaced if it replaced something. Two
of the current constants exist because an earlier approach was wrong in a way that is worth
remembering, and the docstrings say so. Follow that pattern.

Do not tune a parameter to minimise the observed score on the 104 matches in this
repository. That sample is what the parameters are validated against, and fitting to it
measures nothing.
