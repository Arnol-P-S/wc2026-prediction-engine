"""The scoring model: Elo to goal rates to a score grid to a pick.

This module is pure. It imports nothing from the dataset and holds no tournament
state, so every function here can be exercised in isolation. The pipeline is:

    1. Elo difference gives a win expectancy and an expected goal total.
    2. That splits into home and away goal rates (lambdas).
    3. Independent Poissons give a score grid, corrected by the Dixon-Coles term
       that fixes the well-known deficit in low-scoring cells.
    4. Where a de-vigged bookmaker line exists, the grid is refitted to a blend of
       model and market, then draw scorelines are inflated to match the observed
       draw rate.
    5. The submitted scoreline maximises expected points under the game's rules.

Every constant that shapes the model is defined here with the reasoning behind it.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

MAX_GOALS = 8
"""Score grid runs 0-8 per side. Beyond that the Poisson mass is negligible."""

HOST_ELO_BONUS = 75.0
"""Elo points added when a host nation plays in its own country."""

BASE_GOAL_TOTAL = 2.45
MISMATCH_GOAL_SLOPE = 0.0016
MAX_GOAL_TOTAL = 4.4
"""Expected goals rise with the mismatch: a rout produces more goals than a
tight game. Calibrated on the base rate, capped so a huge Elo gap cannot run away."""

DC_RHO = -0.15
"""Dixon-Coles low-score correction. Independent Poissons under-predict 0-0 and
1-1 and over-predict 1-0 and 0-1; this reweights those four cells. The literature
band is roughly -0.03 to -0.15 and the model sits at the strong end of it."""

DRAW_INFLATE = 1.40
"""Multiplier on the draw diagonal (k,k) before renormalising.

This replaced an earlier post-grid multiplier applied to the draw *bucket*. That
version was incoherent: it rescaled a bucket without touching the scorelines
inside it, was blind to how strong the favourite was, and needed a hard cap to
stop it flipping favourites. Inflating the diagonal inside the grid is coherent
(the grid still sums to 1) and self-limiting, because a heavy favourite carries
little draw mass and therefore barely moves, so no cap is needed.

Set so the mean draw probability across the 72 group fixtures lands between the
historical group-stage rate near 26% and the rate this tournament actually
produced, then frozen. It is deliberately not tuned to minimise the observed
Brier score, which on a sample this size would be overfitting."""

MARKET_WEIGHT_VERIFIED = 0.70
"""Blend weight for lines de-vigged from two independent books."""

MARKET_WEIGHT_EARLY = 0.45
"""Blend weight for single-source lines, which are noisier and often stale."""

SCORER_MARKET_WEIGHT = 0.60
"""Blend weight for de-vigged anytime-goalscorer probabilities. Lower than the
1X2 weight because scorer cards carry a far fatter margin, often 140-160%."""

EXACT_SCORE_POINTS = 30
RESULT_POINTS = 10
"""Game scoring. An exact score pays 30 and a correct result pays 10, so the
marginal value of being exact *given* the result is right is 20. That is why the
expected-points term below is 20 * P(scoreline) + 10 * P(result)."""


@dataclass(frozen=True)
class Prediction:
    """A fully resolved match prediction."""

    p_home: float
    p_draw: float
    p_away: float
    score: tuple[int, int]
    ev_points: float
    lambdas: tuple[float, float]
    top_scores: tuple[tuple[tuple[int, int], float], ...] = ()
    grid: dict[tuple[int, int], float] | None = None


def win_expectancy(elo_diff: float) -> float:
    """Standard Elo logistic, 400-point divisor."""
    return 1.0 / (1.0 + 10.0 ** (-elo_diff / 400.0))


def goal_lambdas(
    elo_home: float, elo_away: float, mu_override: float | None = None
) -> tuple[float, float]:
    """Split an expected goal total between the two sides by win expectancy.

    `mu_override` comes from a bookmaker over/under signal and replaces the
    Elo-derived total when one is available.
    """
    diff = elo_home - elo_away
    expectancy = win_expectancy(diff)
    mu_total = (
        mu_override
        if mu_override
        else min(BASE_GOAL_TOTAL + MISMATCH_GOAL_SLOPE * abs(diff), MAX_GOAL_TOTAL)
    )
    return mu_total * expectancy, mu_total * (1.0 - expectancy)


def poisson_pmf(lam: float, k: int) -> float:
    return math.exp(-lam) * lam**k / math.factorial(k)


def dixon_coles_tau(home_goals: int, away_goals: int, lh: float, la: float) -> float:
    """Correction factor for the four low-scoring cells; 1.0 everywhere else."""
    if home_goals == 0 and away_goals == 0:
        return 1.0 - lh * la * DC_RHO
    if home_goals == 1 and away_goals == 1:
        return 1.0 - DC_RHO
    if home_goals == 0 and away_goals == 1:
        return 1.0 + lh * DC_RHO
    if home_goals == 1 and away_goals == 0:
        return 1.0 + la * DC_RHO
    return 1.0


def score_grid(lh: float, la: float) -> dict[tuple[int, int], float]:
    """Normalised probability of every scoreline from 0-0 up to MAX_GOALS."""
    grid = {
        (h, a): poisson_pmf(lh, h) * poisson_pmf(la, a) * dixon_coles_tau(h, a, lh, la)
        for h in range(MAX_GOALS + 1)
        for a in range(MAX_GOALS + 1)
    }
    total = sum(grid.values())
    return {score: p / total for score, p in grid.items()}


def bucket_probs(grid: dict[tuple[int, int], float]) -> tuple[float, float, float]:
    """Collapse a score grid to (P(home win), P(draw), P(away win))."""
    p_home = sum(p for (h, a), p in grid.items() if h > a)
    p_draw = sum(p for (h, a), p in grid.items() if h == a)
    return p_home, p_draw, 1.0 - p_home - p_draw


def blend(
    model: tuple[float, float, float],
    market: tuple[float, float, float] | None,
    weight: float,
) -> tuple[float, float, float]:
    """Weighted average of model and market probabilities, renormalised."""
    if market is None:
        target = list(model)
    else:
        target = [
            weight * mk + (1.0 - weight) * md
            for mk, md in zip(market, model, strict=True)
        ]
    norm = sum(target)
    return target[0] / norm, target[1] / norm, target[2] / norm


def rescale_to_buckets(
    grid: dict[tuple[int, int], float], target: tuple[float, float, float]
) -> dict[tuple[int, int], float]:
    """Scale each result bucket so its total matches `target`."""
    model = bucket_probs(grid)
    scale = [t / m if m > 0 else 0.0 for t, m in zip(target, model, strict=True)]

    def factor(home_goals: int, away_goals: int) -> float:
        if home_goals > away_goals:
            return scale[0]
        return scale[1] if home_goals == away_goals else scale[2]

    return {s: p * factor(*s) for s, p in grid.items()}


def fit_lambdas_to_targets(
    mu_total: float, target: tuple[float, float, float]
) -> tuple[float, float]:
    """Find the goal split whose grid reproduces the target home/away ratio.

    Blending model and market moves the result probabilities but says nothing
    about scorelines. Refitting the goal rates to the blended result, rather than
    scaling buckets of a grid that no longer matches them, keeps the exact-score
    distribution coherent. Skipping this once flipped a match outright, because a
    rescaled bucket can leave its most likely scoreline pointing the other way.
    """
    ratio = target[0] / (target[0] + target[2])
    lo, hi = 0.02, 0.98
    for _ in range(40):
        share = (lo + hi) / 2.0
        p_home, _, p_away = bucket_probs(
            score_grid(mu_total * share, mu_total * (1 - share))
        )
        if p_home / (p_home + p_away) < ratio:
            lo = share
        else:
            hi = share
    share = (lo + hi) / 2.0
    return mu_total * share, mu_total * (1.0 - share)


def inflate_draws(
    grid: dict[tuple[int, int], float], inflate: float | None = None
) -> dict[tuple[int, int], float]:
    """Multiply the draw diagonal and renormalise. See DRAW_INFLATE.

    `inflate` defaults to DRAW_INFLATE read at call time rather than at import,
    so a calibration sweep can vary the module constant and see it take effect.
    """
    factor = DRAW_INFLATE if inflate is None else inflate
    lifted = {s: (p * factor if s[0] == s[1] else p) for s, p in grid.items()}
    total = sum(lifted.values())
    return {s: p / total for s, p in lifted.items()}


def _points_scorer(grid: dict[tuple[int, int], float]):
    """Build an expected-points function with the result buckets computed once."""
    p_home, p_draw, p_away = bucket_probs(grid)
    marginal_exact = EXACT_SCORE_POINTS - RESULT_POINTS

    def points(score: tuple[int, int]) -> float:
        home_goals, away_goals = score
        bucket = (
            p_home
            if home_goals > away_goals
            else p_draw
            if home_goals == away_goals
            else p_away
        )
        return marginal_exact * grid[score] + RESULT_POINTS * bucket

    return points


def expected_points(grid: dict[tuple[int, int], float], score: tuple[int, int]) -> float:
    """Expected points from submitting `score`: 20 * P(exact) + 10 * P(result)."""
    return _points_scorer(grid)(score)


def top_scorelines(
    grid: dict[tuple[int, int], float], n: int
) -> tuple[tuple[tuple[int, int], float], ...]:
    """The n highest expected-points scorelines, best first."""
    points = _points_scorer(grid)
    return tuple((s, points(s)) for s in sorted(grid, key=points, reverse=True)[:n])


def best_scoreline(
    grid: dict[tuple[int, int], float],
) -> tuple[tuple[int, int], float]:
    """The expected-points maximising scoreline for a group-stage match."""
    points = _points_scorer(grid)
    pick = max(grid, key=points)
    return pick, points(pick)


DRAW_EXACT_DISCOUNT = 0.25
"""A drawn knockout pick only pays the exact bonus if the tie is still level when
extra time ends *and* the named shootout winner is right. Both are close to
coin-flips, so the joint chance is a quarter, not a half. Using a half here
systematically overrated 1-1 picks."""


def best_scoreline_knockout(
    grid: dict[tuple[int, int], float], p_home: float, p_away: float
) -> tuple[int, int]:
    """The scoreline to submit for a knockout tie.

    Knockout scoring works on who advances, not the 90-minute result. Naming the
    favourite maximises the result term, and since that term is then fixed, the
    scoreline choice reduces to maximising the chance of being exactly right among
    scorelines where the favourite goes through. Discounting draws biases the pick
    toward a decisive favourite scoreline over a draw resting on a coin-flip.
    """
    favourite_home = p_home >= p_away

    def exact_chance(score: tuple[int, int]) -> float:
        home_goals, away_goals = score
        if home_goals == away_goals:
            return grid[score] * DRAW_EXACT_DISCOUNT
        favourite_wins = (
            home_goals > away_goals if favourite_home else away_goals > home_goals
        )
        return grid[score] if favourite_wins else 0.0

    return max(grid, key=exact_chance)


def resolution_probs(p_draw: float) -> tuple[float, float, float]:
    """P(normal time), P(extra time), P(shootout) for a knockout tie.

    `p_draw` is the chance the tie is level after 90 minutes. Of those, roughly
    half are settled in extra time and half go to penalties. Normal time is
    therefore the single likeliest finish unless p_draw exceeds about two thirds,
    which never happens in practice.
    """
    return 1.0 - p_draw, p_draw * 0.5, p_draw * 0.5


def build_prediction(
    lambdas: tuple[float, float],
    market: tuple[float, float, float] | None = None,
    weight: float = MARKET_WEIGHT_VERIFIED,
    draw_inflate: float | None = None,
) -> Prediction:
    """Run goal rates through market blending and draw inflation to a final pick."""
    grid = score_grid(*lambdas)
    target = blend(bucket_probs(grid), market, weight)
    fitted = fit_lambdas_to_targets(sum(lambdas), target)
    grid = rescale_to_buckets(score_grid(*fitted), target)
    grid = inflate_draws(grid, draw_inflate)
    p_home, p_draw, p_away = bucket_probs(grid)
    score, ev = best_scoreline(grid)
    return Prediction(
        p_home, p_draw, p_away, score, ev, fitted, top_scorelines(grid, 3), grid
    )
