"""Tests for wc2026.grading: points under the game rules, and calibration scores.

The season is frozen, so the graded totals are ground truth and any drift in the
engine or the dataset shows up here as a changed headline number.
"""

from __future__ import annotations

import math

import pytest

from wc2026.bracket import confirmed_bracket
from wc2026.grading import (
    advancing,
    brier_score,
    grade_all,
    grade_match,
    log_loss,
    normalise_name,
    ranked_probability_score,
    result_bucket,
    scorer_hit,
    summarise,
)

CERTAIN_HOME = {"H": 1.0, "D": 0.0, "A": 0.0}
CERTAIN_DRAW = {"H": 0.0, "D": 1.0, "A": 0.0}
CERTAIN_AWAY = {"H": 0.0, "D": 0.0, "A": 1.0}
FAVOURITE = {"H": 0.5, "D": 0.3, "A": 0.2}
UNIFORM = {"H": 1 / 3, "D": 1 / 3, "A": 1 / 3}


@pytest.fixture(scope="module")
def graded() -> list[dict[str, object]]:
    return grade_all()


@pytest.fixture(scope="module")
def by_match(graded: list[dict[str, object]]) -> dict[int, dict[str, object]]:
    return {int(row["match"]): row for row in graded}


@pytest.mark.parametrize(
    ("home_goals", "away_goals", "expected"),
    [(2, 1, "H"), (1, 1, "D"), (0, 0, "D"), (0, 3, "A"), (3, 4, "A")],
)
def test_result_bucket(home_goals: int, away_goals: int, expected: str) -> None:
    assert result_bucket(home_goals, away_goals) == expected


@pytest.mark.parametrize(
    ("probs", "actual"),
    [(CERTAIN_HOME, "H"), (CERTAIN_DRAW, "D"), (CERTAIN_AWAY, "A")],
)
def test_rps_zero_for_perfect_confident_forecast(
    probs: dict[str, float], actual: str
) -> None:
    assert ranked_probability_score(probs, actual) == pytest.approx(0.0)


def test_rps_punishes_a_far_miss_harder_than_a_near_miss() -> None:
    """The whole point of RPS: home < draw < away is an ordered scale, so calling an
    away win when the home side won is a worse forecast than calling a draw."""
    near = ranked_probability_score(CERTAIN_DRAW, "H")
    far = ranked_probability_score(CERTAIN_AWAY, "H")
    assert far > near
    assert near == pytest.approx(0.5)
    assert far == pytest.approx(1.0)


def test_brier_cannot_tell_the_near_miss_from_the_far_miss() -> None:
    """Why RPS is the primary metric: Brier gives both wrong calls the same score."""
    assert brier_score(CERTAIN_DRAW, "H") == pytest.approx(brier_score(CERTAIN_AWAY, "H"))


@pytest.mark.parametrize(
    "probs", [CERTAIN_HOME, CERTAIN_DRAW, CERTAIN_AWAY, FAVOURITE, UNIFORM]
)
@pytest.mark.parametrize("actual", ["H", "D", "A"])
def test_rps_is_bounded(probs: dict[str, float], actual: str) -> None:
    assert 0.0 <= ranked_probability_score(probs, actual) <= 1.0


@pytest.mark.parametrize(
    ("actual", "expected"),
    # H: (0.5-1)^2 + (0.8-1)^2 over 2. D: (0.5-0)^2 + (0.8-1)^2 over 2.
    # A: (0.5-0)^2 + (0.8-0)^2 over 2.
    [("H", 0.145), ("D", 0.145), ("A", 0.445)],
)
def test_rps_hand_computed(actual: str, expected: float) -> None:
    assert ranked_probability_score(FAVOURITE, actual) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("probs", "actual", "expected"),
    [
        (FAVOURITE, "H", 0.38),  # 0.25 + 0.09 + 0.04
        (FAVOURITE, "A", 0.98),  # 0.25 + 0.09 + 0.64
        (CERTAIN_HOME, "H", 0.0),
        (CERTAIN_HOME, "A", 2.0),  # the worst possible three-outcome Brier
    ],
)
def test_brier_score(probs: dict[str, float], actual: str, expected: float) -> None:
    assert brier_score(probs, actual) == pytest.approx(expected)


@pytest.mark.parametrize(
    ("probs", "actual", "expected"),
    [
        (FAVOURITE, "H", -math.log(0.5)),
        (CERTAIN_HOME, "H", 0.0),
        (UNIFORM, "D", math.log(3)),
    ],
)
def test_log_loss(probs: dict[str, float], actual: str, expected: float) -> None:
    assert log_loss(probs, actual) == pytest.approx(expected)


def test_log_loss_stays_finite_on_a_zero_probability_outcome() -> None:
    """A model that ruled the result out entirely must still produce a usable number,
    otherwise one such match poisons the season mean."""
    loss = log_loss(CERTAIN_HOME, "A")
    assert math.isfinite(loss)
    assert loss == pytest.approx(-math.log(1e-15))
    assert loss > log_loss(UNIFORM, "A")


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("Son Heung-min", "son heung min"),
        ("SON HEUNG-MIN", "son heung min"),
        ("J. Bellingham", "j bellingham"),
        ("  Harry Kane  ", "harry kane"),
    ],
)
def test_normalise_name(raw: str, expected: str) -> None:
    assert normalise_name(raw) == expected


@pytest.mark.parametrize(
    ("pick", "actual_scorers"),
    [
        ("Son Heung-Min", ["Son Heung-min"]),  # hyphen and case variant
        ("HARRY KANE", ["Jude Bellingham", "Harry Kane"]),
        ("Kane", ["Harry Kane"]),  # pick is a substring of the feed name
        ("Harry Kane", ["Kane"]),  # feed name is a substring of the pick
        ("J. Bellingham", ["J Bellingham"]),
    ],
)
def test_scorer_hit_matches_name_variants(pick: str, actual_scorers: list[str]) -> None:
    assert scorer_hit(pick, actual_scorers, (2, 0)) is True


@pytest.mark.parametrize(
    ("pick", "actual_scorers"),
    [
        ("Lionel Messi", ["Harry Kane", "Jude Bellingham"]),
        ("Harry Kane", []),
        # Accents are not folded, so a feed that spells names with diacritics would
        # silently stop matching the accent-free dataset pools.
        ("Julián Álvarez", ["Julian Alvarez"]),
    ],
)
def test_scorer_hit_rejects_a_name_that_did_not_score(
    pick: str, actual_scorers: list[str]
) -> None:
    assert scorer_hit(pick, actual_scorers, (2, 0)) is False


@pytest.mark.parametrize(
    ("score", "expected"),
    [((0, 0), True), ((1, 0), False), ((0, 1), False), ((1, 1), False)],
)
def test_no_goal_scorers_pays_only_on_a_goalless_draw(
    score: tuple[int, int], expected: bool
) -> None:
    assert scorer_hit("No Goal Scorers", [], score) is expected


@pytest.mark.parametrize(
    ("hg", "ag", "declared", "expected"),
    [
        (2, 1, None, "Spain"),
        (0, 3, None, "Argentina"),
        (1, 1, "Argentina", "Argentina"),  # level after 90, shootout decides
        (0, 0, "Spain", "Spain"),
        (1, 1, None, None),  # nobody declared, so nobody advances
    ],
)
def test_advancing(hg: int, ag: int, declared: str | None, expected: str | None) -> None:
    assert advancing("Spain", "Argentina", hg, ag, declared) == expected


def test_grade_match_exact_score_plus_scorer(
    by_match: dict[int, dict[str, object]],
) -> None:
    """M67 Panama 0-2 England: the scoreline called exactly, Kane among the scorers."""
    row = by_match[67]
    assert (row["pick"], row["actual"]) == ("0-2", "0-2")
    assert (row["exact_hit"], row["outcome_hit"], row["scorer_hit"]) == (1, 1, 1)
    assert row["points"] == 40


def test_grade_match_result_only(by_match: dict[int, dict[str, object]]) -> None:
    """M2 South Korea 2-1 Czechia: right winner off a 1-0 pick, wrong scorer."""
    row = by_match[2]
    assert (row["pick"], row["actual"]) == ("1-0", "2-1")
    assert (row["exact_hit"], row["outcome_hit"], row["scorer_hit"]) == (0, 1, 0)
    assert row["points"] == 10


def test_grade_match_total_miss(by_match: dict[int, dict[str, object]]) -> None:
    """M3 Canada 1-1 Bosnia: a 1-0 pick, and David did not score."""
    row = by_match[3]
    assert (row["pick"], row["actual"]) == ("1-0", "1-1")
    assert (row["exact_hit"], row["outcome_hit"], row["scorer_hit"]) == (0, 0, 0)
    assert row["points"] == 0


def test_grade_match_no_goal_scorers_on_a_scoring_game(
    by_match: dict[int, dict[str, object]],
) -> None:
    """M70 DR Congo 3-1 Uzbekistan: the 0-0 plus 'No Goal Scorers' pick pays nothing."""
    row = by_match[70]
    assert (row["scorer_pick"], row["actual"]) == ("No Goal Scorers", "3-1")
    assert row["scorer_hit"] == 0
    assert row["points"] == 0


def test_knockout_exact_needs_the_right_team_to_advance(
    by_match: dict[int, dict[str, object]],
) -> None:
    """M75 Netherlands 1-1 Morocco: the 90-minute scoreline was called perfectly, but
    Morocco won the shootout, so neither the exact nor the result point is earned."""
    row = by_match[75]
    assert row["pick"] == row["actual"] == "1-1"
    assert (row["exact_hit"], row["outcome_hit"]) == (0, 0)
    assert (row["res_pick"], row["res_actual"]) == ("PENS", "PENS")
    assert (row["res_hit"], row["scorer_hit"]) == (1, 1)
    assert row["points"] == 20  # finish call plus scorer only


def test_knockout_exact_with_the_declared_shootout_winner(
    by_match: dict[int, dict[str, object]],
) -> None:
    """M88 Australia 1-1 Egypt: same shape as M75 but Egypt was the declared winner,
    so the scoreline, the result and the penalties call all land."""
    row = by_match[88]
    assert row["pick"] == row["actual"] == "1-1"
    assert (row["exact_hit"], row["outcome_hit"], row["res_hit"]) == (1, 1, 1)
    assert row["scorer_hit"] == 0
    assert row["points"] == 40


def test_knockout_scores_on_who_advanced_not_the_ninety_minute_bucket(
    by_match: dict[int, dict[str, object]],
) -> None:
    """M76 Brazil 2-1 Japan: a 1-1 pick with Brazil named on penalties. The 90-minute
    buckets disagree (draw picked, home win happened) yet Brazil advanced either way."""
    row = by_match[76]
    assert result_bucket(1, 1) != result_bucket(2, 1)
    assert (row["pick"], row["actual"]) == ("1-1", "2-1")
    assert row["outcome_hit"] == 1
    assert row["exact_hit"] == 0
    assert row["points"] == 10


def test_knockout_total_miss(by_match: dict[int, dict[str, object]]) -> None:
    """M96 Switzerland 0-0 Colombia: Colombia picked to win in normal time, Switzerland
    went through on penalties."""
    row = by_match[96]
    assert (row["pick"], row["actual"]) == ("0-1", "0-0")
    assert (row["outcome_hit"], row["exact_hit"], row["res_hit"]) == (0, 0, 0)
    assert row["points"] == 0


def test_grade_match_returns_none_without_a_result_or_a_pick() -> None:
    assert grade_match(999) is None


def test_points_are_the_sum_of_the_scoring_rules(graded: list[dict[str, object]]) -> None:
    """Exact 30 or result 10, plus 10 per scorer hit and 10 per knockout finish call."""
    for row in graded:
        base = 30 if row["exact_hit"] else 10 if row["outcome_hit"] else 0
        expected = base + 10 * int(row["scorer_hit"]) + 10 * int(row["res_hit"])
        assert row["points"] == expected, row["match"]


def test_an_exact_score_always_implies_the_result(
    graded: list[dict[str, object]],
) -> None:
    for row in graded:
        assert not row["exact_hit"] or row["outcome_hit"]


def test_only_knockout_ties_are_graded_on_the_finish_call(
    graded: list[dict[str, object]],
) -> None:
    bracket = confirmed_bracket()
    for row in graded:
        if row["res_pick"]:
            assert int(row["match"]) in bracket


def test_grade_all_is_in_match_order(graded: list[dict[str, object]]) -> None:
    matches = [int(row["match"]) for row in graded]
    assert matches == sorted(matches)
    assert len(set(matches)) == len(matches)


def test_per_match_calibration_scores_are_in_range(
    graded: list[dict[str, object]],
) -> None:
    for row in graded:
        assert 0.0 <= float(row["rps"]) <= 1.0
        assert 0.0 <= float(row["brier"]) <= 2.0
        assert float(row["logloss"]) >= 0.0


def test_summarise_of_nothing_is_empty() -> None:
    assert summarise([]) == {}


def test_summarise_reproduces_the_verified_season(
    graded: list[dict[str, object]],
) -> None:
    """Ground truth for the frozen 2026 season: any change here means the engine,
    the picks or the results moved."""
    totals = summarise(graded)
    assert totals["matches"] == 104
    assert totals["points"] == 1490
    assert totals["outcomes"] == 65
    assert totals["exact"] == 10
    assert totals["scorers"] == 44
    assert totals["resolutions"] == 20
    assert totals["resolutions_graded"] == 32
    assert round(totals["rps"], 3) == 0.140
    assert round(totals["brier"], 3) == 0.458
    assert round(totals["logloss"], 3) == 0.777
