## What this changes

<!-- One or two sentences. What is different after this merges? -->

## Why

<!-- The problem being solved, not a restatement of the diff. -->

## Effect on the published results

- [ ] No change: `wc2026 grade` still reports 1490 points over 104 matches, RPS 0.140
- [ ] Numbers moved, and the change is explained below

<!-- If the numbers moved, give the before and after for points, RPS and Brier,
     and say why the new figures are better. Never fix this by editing the
     expected values in tests/test_regression.py. -->

## Checks

- [ ] `ruff check src tests` clean
- [ ] `ruff format --check src tests` clean
- [ ] `pytest` green
- [ ] New behaviour has a test
- [ ] Data changes went into `src/wc2026/dataset/`, not into engine code
