"""Unit tests for the pure scoring math in :mod:`wc2026.model`."""

from __future__ import annotations

import math
from itertools import pairwise

import pytest

from wc2026.model import (
    BASE_GOAL_TOTAL,
    DC_RHO,
    DRAW_EXACT_DISCOUNT,
    DRAW_INFLATE,
    EXACT_SCORE_POINTS,
    MAX_GOAL_TOTAL,
    MAX_GOALS,
    MISMATCH_GOAL_SLOPE,
    RESULT_POINTS,
    best_scoreline,
    best_scoreline_knockout,
    blend,
    bucket_probs,
    build_prediction,
    dixon_coles_tau,
    expected_points,
    fit_lambdas_to_targets,
    goal_lambdas,
    inflate_draws,
    poisson_pmf,
    rescale_to_buckets,
    resolution_probs,
    score_grid,
    top_scorelines,
    win_expectancy,
)

Grid = dict[tuple[int, int], float]


def independent_grid(lh: float, la: float) -> Grid:
    """Normalised product of two independent Poissons, i.e. the grid with no
    Dixon-Coles correction. Used as the baseline the correction is measured against.
    """
    raw = {
        (h, a): poisson_pmf(lh, h) * poisson_pmf(la, a)
        for h in range(MAX_GOALS + 1)
        for a in range(MAX_GOALS + 1)
    }
    total = sum(raw.values())
    return {score: p / total for score, p in raw.items()}


# --------------------------------------------------------------------------- #
# win_expectancy
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("elo_diff", "expected"),
    [
        (0.0, 0.5),
        (400.0, 10.0 / 11.0),  # textbook: a 400-point edge is 10-to-1 odds
        (-400.0, 1.0 / 11.0),
        (200.0, 1.0 / (1.0 + 10.0**-0.5)),
    ],
)
def test_win_expectancy_known_values(elo_diff: float, expected: float) -> None:
    assert win_expectancy(elo_diff) == pytest.approx(expected)


def test_win_expectancy_is_strictly_increasing() -> None:
    diffs = [-800.0, -400.0, -150.0, -1.0, 0.0, 1.0, 150.0, 400.0, 800.0]
    values = [win_expectancy(d) for d in diffs]
    assert all(a < b for a, b in pairwise(values))


@pytest.mark.parametrize("elo_diff", [-3000.0, -600.0, 0.0, 600.0, 3000.0])
def test_win_expectancy_bounded_and_complementary(elo_diff: float) -> None:
    """Reversing the fixture must give the complementary probability, otherwise the
    home and away goal rates would not sum to the intended total."""
    value = win_expectancy(elo_diff)
    assert 0.0 < value < 1.0
    assert value + win_expectancy(-elo_diff) == pytest.approx(1.0)


# --------------------------------------------------------------------------- #
# goal_lambdas
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("elo_home", "elo_away"),
    [(1800.0, 1800.0), (1900.0, 1700.0), (1650.0, 1980.0), (2000.0, 1999.0)],
)
def test_goal_lambdas_sum_to_elo_derived_total(elo_home: float, elo_away: float) -> None:
    diff = elo_home - elo_away
    expected_total = min(
        BASE_GOAL_TOTAL + MISMATCH_GOAL_SLOPE * abs(diff), MAX_GOAL_TOTAL
    )
    lh, la = goal_lambdas(elo_home, elo_away)
    assert lh + la == pytest.approx(expected_total)


def test_goal_lambdas_split_follows_win_expectancy() -> None:
    lh, la = goal_lambdas(1900.0, 1700.0)
    assert lh / (lh + la) == pytest.approx(win_expectancy(200.0))
    assert lh > la


def test_goal_lambdas_equal_elo_splits_evenly() -> None:
    lh, la = goal_lambdas(1750.0, 1750.0)
    assert lh == pytest.approx(la)
    assert lh + la == pytest.approx(BASE_GOAL_TOTAL)


def test_mu_override_bypasses_elo_total() -> None:
    """A bookmaker over/under signal must set the total outright; only the split
    stays Elo-driven."""
    lh, la = goal_lambdas(1900.0, 1700.0, mu_override=1.9)
    assert lh + la == pytest.approx(1.9)
    assert lh / (lh + la) == pytest.approx(win_expectancy(200.0))


def test_mu_override_can_exceed_the_elo_cap() -> None:
    lh, la = goal_lambdas(1800.0, 1800.0, mu_override=5.2)
    assert lh + la == pytest.approx(5.2)


def test_goal_total_cap_binds_at_a_huge_elo_gap() -> None:
    """Without the cap a 1900-point gap would imply 5.5 goals, which never happens."""
    uncapped = BASE_GOAL_TOTAL + MISMATCH_GOAL_SLOPE * 1900.0
    assert uncapped > MAX_GOAL_TOTAL
    lh, la = goal_lambdas(2000.0, 100.0)
    assert lh + la == pytest.approx(MAX_GOAL_TOTAL)
    assert la < 0.001  # the whole total lands on the overwhelming favourite


def test_goal_total_cap_does_not_bind_at_a_normal_gap() -> None:
    lh, la = goal_lambdas(1850.0, 1750.0)
    assert lh + la == pytest.approx(BASE_GOAL_TOTAL + MISMATCH_GOAL_SLOPE * 100.0)
    assert lh + la < MAX_GOAL_TOTAL


# --------------------------------------------------------------------------- #
# poisson_pmf
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("lam", "k", "expected"),
    [
        (2.0, 0, math.exp(-2.0)),
        (1.0, 1, math.exp(-1.0)),
        (3.0, 2, math.exp(-3.0) * 9.0 / 2.0),
        (1.5, 3, math.exp(-1.5) * 1.5**3 / 6.0),
    ],
)
def test_poisson_pmf_closed_form(lam: float, k: int, expected: float) -> None:
    assert poisson_pmf(lam, k) == pytest.approx(expected)


@pytest.mark.parametrize("lam", [0.4, 1.3, 2.6, 4.4])
def test_poisson_pmf_sums_to_one(lam: float) -> None:
    assert sum(poisson_pmf(lam, k) for k in range(60)) == pytest.approx(1.0)


@pytest.mark.parametrize("lam", [0.8, 1.6, 2.4, 3.0])
def test_poisson_mass_beyond_the_grid_is_negligible(lam: float) -> None:
    """Justifies truncating each side at MAX_GOALS instead of modelling a tail:
    even at the highest single-side rate the model produces, the lost mass is
    smaller than the rounding in a de-vigged price."""
    tail = 1.0 - sum(poisson_pmf(lam, k) for k in range(MAX_GOALS + 1))
    assert tail < 5e-3


# --------------------------------------------------------------------------- #
# dixon_coles_tau
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("home_goals", "away_goals"),
    [(0, 2), (2, 0), (1, 2), (2, 1), (2, 2), (3, 0), (0, 3), (4, 5), (8, 8)],
)
def test_tau_is_identity_outside_the_four_low_cells(
    home_goals: int, away_goals: int
) -> None:
    assert dixon_coles_tau(home_goals, away_goals, 1.4, 1.1) == 1.0


def test_tau_direction_matches_the_negative_rho() -> None:
    lh, la = 1.4, 1.1
    assert DC_RHO < 0
    assert dixon_coles_tau(0, 0, lh, la) > 1.0
    assert dixon_coles_tau(1, 1, lh, la) > 1.0
    assert dixon_coles_tau(1, 0, lh, la) < 1.0
    assert dixon_coles_tau(0, 1, lh, la) < 1.0


def test_tau_one_one_value_is_independent_of_the_rates() -> None:
    assert dixon_coles_tau(1, 1, 0.6, 2.9) == pytest.approx(1.0 - DC_RHO)
    assert dixon_coles_tau(1, 1, 2.2, 0.4) == pytest.approx(1.0 - DC_RHO)


@pytest.mark.parametrize(("lh", "la"), [(1.4, 1.1), (2.1, 0.7), (0.9, 1.6)])
def test_correction_lifts_draws_and_cuts_one_nil_in_the_grid(
    lh: float, la: float
) -> None:
    """The correction has to survive normalisation, not just move the raw weights."""
    corrected = score_grid(lh, la)
    baseline = independent_grid(lh, la)
    assert corrected[(0, 0)] > baseline[(0, 0)]
    assert corrected[(1, 1)] > baseline[(1, 1)]
    assert corrected[(1, 0)] < baseline[(1, 0)]
    assert corrected[(0, 1)] < baseline[(0, 1)]


# --------------------------------------------------------------------------- #
# score_grid
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(("lh", "la"), [(0.5, 0.4), (1.3, 1.3), (2.8, 0.6), (4.0, 3.1)])
def test_score_grid_is_a_probability_distribution(lh: float, la: float) -> None:
    grid = score_grid(lh, la)
    assert len(grid) == (MAX_GOALS + 1) ** 2
    assert all(p >= 0.0 for p in grid.values())
    assert sum(grid.values()) == pytest.approx(1.0, abs=1e-12)


def test_score_grid_is_symmetric_when_the_rates_are_equal() -> None:
    grid = score_grid(1.3, 1.3)
    assert all(
        grid[(h, a)] == pytest.approx(grid[(a, h)])
        for h in range(MAX_GOALS + 1)
        for a in range(MAX_GOALS + 1)
    )


def test_score_grid_shifts_mass_toward_the_stronger_side() -> None:
    grid = score_grid(2.4, 0.8)
    assert grid[(2, 0)] > grid[(0, 2)]
    assert grid[(3, 1)] > grid[(1, 3)]


# --------------------------------------------------------------------------- #
# bucket_probs
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(("lh", "la"), [(1.0, 1.0), (2.5, 0.9), (0.7, 2.2), (1.8, 1.4)])
def test_bucket_probs_sum_to_one(lh: float, la: float) -> None:
    assert sum(bucket_probs(score_grid(lh, la))) == pytest.approx(1.0)


def test_bucket_probs_favour_the_stronger_home_side() -> None:
    p_home, p_draw, p_away = bucket_probs(score_grid(2.6, 0.7))
    assert p_home > p_away
    assert p_home > p_draw


def test_bucket_probs_are_level_when_the_rates_are_level() -> None:
    p_home, _, p_away = bucket_probs(score_grid(1.35, 1.35))
    assert p_home == pytest.approx(p_away)


def test_bucket_probs_partition_the_grid() -> None:
    grid = {(1, 0): 0.4, (0, 0): 0.3, (0, 1): 0.3}
    assert bucket_probs(grid) == pytest.approx((0.4, 0.3, 0.3))


# --------------------------------------------------------------------------- #
# blend
# --------------------------------------------------------------------------- #

MODEL_PROBS = (0.42, 0.28, 0.30)
MARKET_PROBS = (0.60, 0.22, 0.18)


def test_blend_without_a_market_returns_the_model() -> None:
    assert blend(MODEL_PROBS, None, 0.70) == pytest.approx(MODEL_PROBS)


def test_blend_at_weight_zero_returns_the_model() -> None:
    assert blend(MODEL_PROBS, MARKET_PROBS, 0.0) == pytest.approx(MODEL_PROBS)


def test_blend_at_weight_one_returns_the_market() -> None:
    assert blend(MODEL_PROBS, MARKET_PROBS, 1.0) == pytest.approx(MARKET_PROBS)


@pytest.mark.parametrize("weight", [0.0, 0.25, 0.45, 0.70, 1.0])
def test_blend_output_is_normalised(weight: float) -> None:
    assert sum(blend(MODEL_PROBS, MARKET_PROBS, weight)) == pytest.approx(1.0)


def test_blend_renormalises_an_imperfect_market_card() -> None:
    """De-vigging rarely lands exactly on 1.0, so the blend must renormalise."""
    sloppy = (0.63, 0.23, 0.19)
    blended = blend(MODEL_PROBS, sloppy, 1.0)
    assert sum(blended) == pytest.approx(1.0)
    assert blended[0] == pytest.approx(0.63 / sum(sloppy))


@pytest.mark.parametrize("weight", [0.2, 0.45, 0.7, 0.9])
def test_blend_moves_monotonically_toward_the_market(weight: float) -> None:
    blended = blend(MODEL_PROBS, MARKET_PROBS, weight)
    assert MODEL_PROBS[0] < blended[0] < MARKET_PROBS[0]


# --------------------------------------------------------------------------- #
# rescale_to_buckets
# --------------------------------------------------------------------------- #

TARGET = (0.55, 0.25, 0.20)


def test_rescale_hits_the_requested_buckets() -> None:
    rescaled = rescale_to_buckets(score_grid(1.5, 1.1), TARGET)
    assert bucket_probs(rescaled) == pytest.approx(TARGET)
    assert sum(rescaled.values()) == pytest.approx(1.0)


def test_rescale_preserves_shape_inside_a_bucket() -> None:
    """Rescaling is bucket-wide, so relative scoreline odds within a bucket must
    be untouched. This is exactly why a rescaled grid alone is not enough and the
    lambdas get refitted."""
    grid = score_grid(1.5, 1.1)
    rescaled = rescale_to_buckets(grid, TARGET)
    assert rescaled[(2, 0)] / rescaled[(1, 0)] == pytest.approx(
        grid[(2, 0)] / grid[(1, 0)]
    )


def test_rescale_to_the_current_buckets_is_a_no_op() -> None:
    grid = score_grid(1.7, 1.2)
    rescaled = rescale_to_buckets(grid, bucket_probs(grid))
    assert all(rescaled[s] == pytest.approx(p) for s, p in grid.items())


# --------------------------------------------------------------------------- #
# fit_lambdas_to_targets
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("mu_total", "target"),
    [
        (2.6, (0.55, 0.25, 0.20)),
        (2.45, (0.33, 0.28, 0.39)),
        (3.4, (0.70, 0.18, 0.12)),
        (2.2, (0.20, 0.30, 0.50)),
    ],
)
def test_refit_reproduces_the_target_home_away_ratio(
    mu_total: float, target: tuple[float, float, float]
) -> None:
    lh, la = fit_lambdas_to_targets(mu_total, target)
    p_home, _, p_away = bucket_probs(score_grid(lh, la))
    wanted = target[0] / (target[0] + target[2])
    assert p_home / (p_home + p_away) == pytest.approx(wanted, abs=1e-9)


@pytest.mark.parametrize("mu_total", [1.9, 2.45, 3.7])
def test_refit_preserves_the_goal_total(mu_total: float) -> None:
    """Only the split may move: the total comes from the over/under signal."""
    assert sum(fit_lambdas_to_targets(mu_total, TARGET)) == pytest.approx(mu_total)


def test_refit_gives_the_stronger_side_the_larger_rate() -> None:
    lh, la = fit_lambdas_to_targets(2.6, (0.62, 0.20, 0.18))
    assert lh > la
    lh, la = fit_lambdas_to_targets(2.6, (0.18, 0.20, 0.62))
    assert lh < la


def test_refit_is_symmetric_for_a_balanced_target() -> None:
    lh, la = fit_lambdas_to_targets(2.6, (0.375, 0.25, 0.375))
    assert lh == pytest.approx(la, abs=1e-9)


# --------------------------------------------------------------------------- #
# inflate_draws
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(("lh", "la"), [(1.3, 1.3), (2.4, 0.8), (0.9, 1.7)])
def test_inflate_draws_keeps_a_valid_distribution(lh: float, la: float) -> None:
    inflated = inflate_draws(score_grid(lh, la))
    assert sum(inflated.values()) == pytest.approx(1.0, abs=1e-12)
    assert all(p >= 0.0 for p in inflated.values())


@pytest.mark.parametrize(("lh", "la"), [(1.3, 1.3), (2.4, 0.8), (0.9, 1.7)])
def test_inflate_draws_raises_the_draw_bucket(lh: float, la: float) -> None:
    grid = score_grid(lh, la)
    assert bucket_probs(inflate_draws(grid))[1] > bucket_probs(grid)[1]


def test_inflate_at_one_is_the_identity() -> None:
    grid = score_grid(1.6, 1.2)
    unchanged = inflate_draws(grid, 1.0)
    assert all(unchanged[s] == pytest.approx(p) for s, p in grid.items())


def test_diagonal_inflation_is_self_limiting_for_a_heavy_favourite() -> None:
    """The property that made the diagonal approach safe without a cap: a side with
    little draw mass barely moves, so the favourite cannot be flipped."""
    coin_flip = score_grid(1.3, 1.3)
    heavy = score_grid(2.8, 0.5)
    coin_flip_shift = (
        bucket_probs(inflate_draws(coin_flip))[1] - bucket_probs(coin_flip)[1]
    )
    heavy_shift = bucket_probs(inflate_draws(heavy))[1] - bucket_probs(heavy)[1]
    assert 0.0 < heavy_shift < coin_flip_shift


def test_inflation_never_flips_the_favourite() -> None:
    for lh, la in [(2.8, 0.5), (1.9, 1.1), (1.05, 1.0), (0.6, 2.4)]:
        grid = score_grid(lh, la)
        before = bucket_probs(grid)
        after = bucket_probs(inflate_draws(grid))
        assert (before[0] > before[2]) == (after[0] > after[2])


def test_inflate_scales_the_diagonal_by_the_declared_multiplier() -> None:
    grid = score_grid(1.5, 1.2)
    inflated = inflate_draws(grid, DRAW_INFLATE)
    # Off-diagonal cells only lose the shared renormalising constant, so their
    # ratio to an inflated diagonal cell must be exactly DRAW_INFLATE.
    lift = (inflated[(1, 1)] / grid[(1, 1)]) / (inflated[(2, 0)] / grid[(2, 0)])
    assert lift == pytest.approx(DRAW_INFLATE)


# --------------------------------------------------------------------------- #
# expected_points
# --------------------------------------------------------------------------- #


def test_expected_points_hand_computed() -> None:
    grid = {(1, 0): 0.4, (0, 0): 0.3, (0, 1): 0.3}
    # 20 * 0.4 exact + 10 * 0.4 result
    assert expected_points(grid, (1, 0)) == pytest.approx(12.0)
    # 20 * 0.3 exact + 10 * 0.3 result
    assert expected_points(grid, (0, 0)) == pytest.approx(9.0)


def test_expected_points_marginal_exact_bonus_is_twenty() -> None:
    """The 20/10 split is what makes a modal scoreline worth chasing at all."""
    assert EXACT_SCORE_POINTS - RESULT_POINTS == 20
    sure_thing = {(1, 0): 1.0}
    assert expected_points(sure_thing, (1, 0)) == pytest.approx(float(EXACT_SCORE_POINTS))


def test_expected_points_rewards_a_likelier_scoreline_in_the_same_bucket() -> None:
    grid = score_grid(1.6, 1.1)
    assert grid[(2, 1)] > grid[(4, 3)]
    assert expected_points(grid, (2, 1)) > expected_points(grid, (4, 3))


# --------------------------------------------------------------------------- #
# best_scoreline and top_scorelines
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("lh", "la"), [(1.2, 1.1), (2.6, 0.8), (0.8, 2.4), (1.6, 1.4), (3.2, 2.9)]
)
def test_best_scoreline_is_the_argmax_of_expected_points(lh: float, la: float) -> None:
    grid = score_grid(lh, la)
    pick, ev = best_scoreline(grid)
    assert ev == pytest.approx(expected_points(grid, pick))
    assert all(expected_points(grid, s) <= ev + 1e-12 for s in grid)


def test_best_scoreline_names_the_favourite_when_the_gap_is_wide() -> None:
    home, away = best_scoreline(score_grid(2.6, 0.7))[0]
    assert home > away


def test_top_scorelines_are_ordered_and_truncated() -> None:
    grid = score_grid(1.5, 1.1)
    top = top_scorelines(grid, 5)
    assert len(top) == 5
    evs = [ev for _, ev in top]
    assert evs == sorted(evs, reverse=True)
    assert all(ev == pytest.approx(expected_points(grid, s)) for s, ev in top)
    assert top[0][0] == best_scoreline(grid)[0]


# --------------------------------------------------------------------------- #
# best_scoreline_knockout
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("lh", "la"),
    [(2.4, 0.9), (0.9, 2.4), (1.6, 1.2), (1.2, 1.6), (1.05, 1.0), (1.0, 1.05)],
)
def test_knockout_pick_never_hands_the_tie_to_the_underdog(lh: float, la: float) -> None:
    grid = score_grid(lh, la)
    p_home, _, p_away = bucket_probs(grid)
    home_goals, away_goals = best_scoreline_knockout(grid, p_home, p_away)
    if home_goals == away_goals:
        return  # a level tie is decided by the named shootout winner
    assert (home_goals > away_goals) == (p_home >= p_away)


def test_knockout_prefers_a_decisive_favourite_over_a_likelier_draw() -> None:
    """1-1 is the single most likely scoreline here, and the group-stage pick takes
    it, but a drawn knockout pick only pays out on a coin-flip inside a coin-flip."""
    grid = score_grid(1.2, 1.1)
    p_home, _, p_away = bucket_probs(grid)
    assert grid[(1, 1)] > grid[(1, 0)]
    assert grid[(1, 1)] * DRAW_EXACT_DISCOUNT < grid[(1, 0)]
    assert best_scoreline(grid)[0] == (1, 1)
    assert best_scoreline_knockout(grid, p_home, p_away) == (1, 0)


def test_knockout_pick_is_mirrored_when_the_fixture_is_reversed() -> None:
    home_pick = best_scoreline_knockout(*_knockout_args(2.1, 0.9))
    away_pick = best_scoreline_knockout(*_knockout_args(0.9, 2.1))
    assert away_pick == (home_pick[1], home_pick[0])


def _knockout_args(
    lh: float, la: float
) -> tuple[dict[tuple[int, int], float], float, float]:
    grid = score_grid(lh, la)
    p_home, _, p_away = bucket_probs(grid)
    return grid, p_home, p_away


def test_knockout_discount_is_the_joint_coin_flip() -> None:
    """A quarter, not a half: the tie must still be level after extra time and the
    named shootout winner must be right."""
    assert pytest.approx(0.5 * 0.5) == DRAW_EXACT_DISCOUNT


# --------------------------------------------------------------------------- #
# resolution_probs
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize("p_draw", [0.0, 0.12, 0.26, 0.35, 0.5, 0.66])
def test_resolution_probs_partition_the_outcomes(p_draw: float) -> None:
    normal, extra, pens = resolution_probs(p_draw)
    assert sum((normal, extra, pens)) == pytest.approx(1.0)
    assert extra == pytest.approx(pens)
    assert extra == pytest.approx(p_draw * 0.5)


@pytest.mark.parametrize("p_draw", [0.05, 0.15, 0.26, 0.35, 0.45, 0.60])
def test_normal_time_dominates_for_any_realistic_draw_rate(p_draw: float) -> None:
    normal, extra, pens = resolution_probs(p_draw)
    assert normal > extra
    assert normal > pens


def test_normal_time_only_loses_above_a_two_thirds_draw_rate() -> None:
    """Documents the stated crossover, which no real fixture reaches."""
    assert resolution_probs(0.66)[0] > resolution_probs(0.66)[1]
    assert resolution_probs(0.70)[0] < resolution_probs(0.70)[1] * 2


# --------------------------------------------------------------------------- #
# build_prediction
# --------------------------------------------------------------------------- #


@pytest.mark.parametrize(
    ("lambdas", "market"),
    [
        ((1.6, 1.1), None),
        ((1.6, 1.1), (0.50, 0.27, 0.23)),
        ((2.4, 0.8), (0.62, 0.22, 0.16)),
        ((0.9, 1.9), (0.20, 0.26, 0.54)),
        ((1.25, 1.25), None),
    ],
)
def test_build_prediction_is_coherent(
    lambdas: tuple[float, float], market: tuple[float, float, float] | None
) -> None:
    prediction = build_prediction(lambdas, market)
    assert prediction.p_home + prediction.p_draw + prediction.p_away == pytest.approx(1.0)
    assert all(0.0 < p < 1.0 for p in (prediction.p_home, prediction.p_draw))
    assert prediction.grid is not None
    assert sum(prediction.grid.values()) == pytest.approx(1.0, abs=1e-12)
    assert prediction.score in prediction.grid
    assert prediction.ev_points == pytest.approx(
        expected_points(prediction.grid, prediction.score)
    )


@pytest.mark.parametrize(
    ("lambdas", "market"),
    [((1.6, 1.1), None), ((1.6, 1.1), (0.50, 0.27, 0.23)), ((2.4, 0.8), None)],
)
def test_build_prediction_top_scores_are_ranked_by_expected_points(
    lambdas: tuple[float, float], market: tuple[float, float, float] | None
) -> None:
    prediction = build_prediction(lambdas, market)
    evs = [ev for _, ev in prediction.top_scores]
    assert len(prediction.top_scores) == 3
    assert evs == sorted(evs, reverse=True)
    assert prediction.top_scores[0][0] == prediction.score
    assert prediction.top_scores[0][1] == pytest.approx(prediction.ev_points)


@pytest.mark.parametrize("lambdas", [(1.6, 1.1), (2.2, 0.9), (1.0, 1.0)])
def test_build_prediction_preserves_the_goal_total(
    lambdas: tuple[float, float],
) -> None:
    assert sum(build_prediction(lambdas, None).lambdas) == pytest.approx(sum(lambdas))


def test_build_prediction_pulls_toward_the_market() -> None:
    """The market is the biggest accuracy lever, so a blended line must actually
    move the posterior in the market's direction."""
    model_only = build_prediction((1.5, 1.2), None)
    blended = build_prediction((1.5, 1.2), (0.60, 0.22, 0.18), 0.70)
    assert model_only.p_home < blended.p_home
    assert model_only.p_away > blended.p_away


def test_build_prediction_at_market_weight_zero_ignores_the_line() -> None:
    ignored = build_prediction((1.5, 1.2), (0.90, 0.05, 0.05), 0.0)
    model_only = build_prediction((1.5, 1.2), None)
    assert ignored.p_home == pytest.approx(model_only.p_home)
    assert ignored.score == model_only.score


def test_build_prediction_draw_inflation_is_applied_last() -> None:
    """With inflation off the buckets sit on the blended target; with it on the draw
    bucket must exceed that target."""
    target = (0.50, 0.27, 0.23)
    plain = build_prediction((1.5, 1.2), target, 1.0, draw_inflate=1.0)
    inflated = build_prediction((1.5, 1.2), target, 1.0)
    assert plain.p_draw == pytest.approx(target[1], abs=1e-6)
    assert inflated.p_draw > plain.p_draw
