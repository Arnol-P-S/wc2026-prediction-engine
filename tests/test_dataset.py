"""Integrity checks over the frozen dataset.

The dataset is hand-maintained: every number here was typed in during the tournament
from research notes. These tests are the guard rail against a bad hand edit, a
duplicated match number, a team renamed in one table but not another, or a bookmaker
line pasted in before the margin was removed. They assert structure and cross-table
consistency only, never that a particular result or price is "right".
"""

from __future__ import annotations

import datetime as dt
from collections import Counter
from typing import Any

import pytest

from wc2026 import dataset
from wc2026.bracket import confirmed_bracket
from wc2026.dataset import (
    ACTUAL_RESOLUTION,
    ATTACK,
    DEFENSE,
    DEFENSE_ADJUST,
    EXTRA_SCORERS,
    FIXTURES,
    HOST_COUNTRY,
    LINEUP_IN,
    LINEUP_OUT,
    MARKET,
    MATCH_NOTES,
    MATCH_SCORER_LEAN,
    PICKS,
    PLAYED,
    SCORER_BACKUP,
    SCORER_MARKET,
    SCORERS,
    SET_PIECE_THREAT,
    SUSPENDED,
    TEAMS,
    TOTALS,
    VERIFIED_MARKET,
)
from wc2026.grading import fixture_context

TEAM_COUNT = 48
GROUP_COUNT = 12
TEAMS_PER_GROUP = 4
GROUP_FIXTURES = 72
TOTAL_MATCHES = 104
FIXTURES_PER_TEAM = 3
GROUP_LABELS = frozenset("ABCDEFGHIJKL")
HOST_CODES = frozenset({"USA", "MEX", "CAN"})
# The documented style-tilt clamp; the blended values must not escape it.
TILT_MIN, TILT_MAX = 0.8, 1.25


# --------------------------------------------------------------------------- teams


def test_tournament_has_48_teams() -> None:
    assert len(TEAMS) == TEAM_COUNT


def test_twelve_groups_of_four() -> None:
    sizes = Counter(group for _, _, group in TEAMS.values())
    assert len(sizes) == GROUP_COUNT
    assert set(sizes.values()) == {TEAMS_PER_GROUP}


@pytest.mark.parametrize("team", sorted(TEAMS))
def test_team_row_is_well_formed(team: str) -> None:
    elo, rank, group = TEAMS[team]
    # bools are ints in Python, so exclude them explicitly
    assert isinstance(elo, int) and not isinstance(elo, bool)
    assert isinstance(rank, int) and not isinstance(rank, bool)
    # A senior international sits far inside these bounds; anything outside is a typo
    # such as a dropped digit, which would silently distort every win expectancy.
    assert 1000 <= elo <= 2500
    assert 1 <= rank <= 211
    assert group in GROUP_LABELS


def test_fifa_ranks_are_unique() -> None:
    """Two teams sharing a rank means one row was copied and not edited."""
    ranks = [rank for _, rank, _ in TEAMS.values()]
    assert len(set(ranks)) == len(ranks)


def test_host_countries_are_teams_with_valid_codes() -> None:
    assert set(HOST_COUNTRY) <= set(TEAMS)
    assert set(HOST_COUNTRY.values()) <= HOST_CODES


# ------------------------------------------------------------------------ fixtures


def test_group_stage_has_72_fixtures() -> None:
    assert len(FIXTURES) == GROUP_FIXTURES


def test_match_numbers_are_exactly_1_to_72() -> None:
    """A gap or a repeat would make a fixture unreachable by match number."""
    numbers = [row[0] for row in FIXTURES]
    assert sorted(numbers) == list(range(1, GROUP_FIXTURES + 1))


@pytest.mark.parametrize("fixture", FIXTURES, ids=lambda f: f"m{f[0]}")
def test_fixture_row_is_well_formed(
    fixture: tuple[int, str, str, str, str, str, str],
) -> None:
    _, date, home, away, group, venue, country = fixture
    assert home in TEAMS
    assert away in TEAMS
    assert home != away
    assert dt.date.fromisoformat(date).year == 2026
    assert country in HOST_CODES
    assert venue
    # The fixture's group label must agree with both teams' own group, otherwise the
    # projected standings would be built from the wrong set of matches.
    assert group == TEAMS[home][2] == TEAMS[away][2]


def test_every_team_plays_three_group_fixtures() -> None:
    appearances = Counter()
    for _, _, home, away, _, _, _ in FIXTURES:
        appearances[home] += 1
        appearances[away] += 1
    assert set(appearances) == set(TEAMS)
    assert set(appearances.values()) == {FIXTURES_PER_TEAM}


def test_no_group_pairing_is_repeated() -> None:
    pairings = [frozenset((row[2], row[3])) for row in FIXTURES]
    assert len(set(pairings)) == len(pairings)


# ------------------------------------------------------------------------- scorers


def test_every_team_has_a_primary_scorer() -> None:
    assert set(SCORERS) == set(TEAMS)


@pytest.mark.parametrize(
    "table",
    [SET_PIECE_THREAT, SCORER_BACKUP, EXTRA_SCORERS],
    ids=["set_piece_threat", "scorer_backup", "extra_scorers"],
)
def test_scorer_tables_only_reference_known_teams(table: dict[str, object]) -> None:
    """A stale team key would silently drop that team's candidates from the pool."""
    assert set(table) <= set(TEAMS)


@pytest.mark.parametrize("team", sorted(EXTRA_SCORERS))
def test_extra_scorers_lists_are_non_empty_and_unique(team: str) -> None:
    names = EXTRA_SCORERS[team]
    assert names
    assert len(set(names)) == len(names)


# ------------------------------------------------------------------------- results


def test_played_covers_all_104_matches() -> None:
    assert sorted(PLAYED) == list(range(1, TOTAL_MATCHES + 1))


@pytest.mark.parametrize("match", sorted(PLAYED))
def test_played_score_is_a_pair_of_non_negative_ints(match: int) -> None:
    score = PLAYED[match]
    assert isinstance(score, tuple)
    assert len(score) == 2
    for goals in score:
        assert isinstance(goals, int) and not isinstance(goals, bool)
        assert goals >= 0


# --------------------------------------------------------------- match-keyed maps

MATCH_KEYED: dict[str, dict[int, Any]] = {
    "MARKET": MARKET,
    "TOTALS": TOTALS,
    "SCORER_MARKET": SCORER_MARKET,
    "LINEUP_OUT": LINEUP_OUT,
    "SUSPENDED": SUSPENDED,
    "LINEUP_IN": LINEUP_IN,
    "DEFENSE_ADJUST": DEFENSE_ADJUST,
    "MATCH_SCORER_LEAN": MATCH_SCORER_LEAN,
    "MATCH_NOTES": MATCH_NOTES,
}


@pytest.mark.parametrize("name", sorted(MATCH_KEYED))
def test_overlay_keys_are_real_match_numbers(name: str) -> None:
    """An off-by-one key attaches an overlay to the wrong game, or to no game at all."""
    keys = MATCH_KEYED[name]
    assert keys, f"{name} is empty"
    for match in keys:
        assert isinstance(match, int) and not isinstance(match, bool)
        assert 1 <= match <= TOTAL_MATCHES


# -------------------------------------------------------------------------- market


@pytest.mark.parametrize("match", sorted(MARKET))
def test_market_triple_is_a_devigged_distribution(match: int) -> None:
    """Summing to 1 is the evidence that the bookmaker margin was actually removed.

    A raw three-way card sums to roughly 1.05-1.10, so a paste of raw implied
    probabilities shows up here immediately.
    """
    probs = MARKET[match]
    assert len(probs) == 3
    assert all(p > 0.0 for p in probs)
    assert sum(probs) == pytest.approx(1.0, abs=0.005)


def test_verified_market_is_a_subset_of_market() -> None:
    """A verified flag without a price would silently fall back to the model."""
    assert set(MARKET) >= VERIFIED_MARKET


@pytest.mark.parametrize("match", sorted(TOTALS))
def test_totals_override_is_a_plausible_goal_expectation(match: int) -> None:
    assert 1.0 < TOTALS[match] < 6.0


@pytest.mark.parametrize("match", sorted(SCORER_MARKET))
def test_scorer_market_probabilities_are_open_unit_interval(match: int) -> None:
    """Anytime-goalscorer anchors blend multiplicatively; 0 or 1 would be absolute."""
    card = SCORER_MARKET[match]
    assert card
    for player, prob in card.items():
        assert player.strip() == player
        assert 0.0 < prob < 1.0


# ------------------------------------------------------------------------ overlays


@pytest.mark.parametrize("match", sorted(MATCH_SCORER_LEAN))
def test_scorer_lean_names_a_team_playing_that_match(match: int) -> None:
    player, team = MATCH_SCORER_LEAN[match]
    assert player
    assert team in TEAMS
    _, home, away, _ = fixture_context(match)
    assert team in (home, away)


@pytest.mark.parametrize("match", sorted(LINEUP_IN))
def test_lineup_in_names_a_team_playing_that_match(match: int) -> None:
    player, team = LINEUP_IN[match]
    assert player
    assert team in TEAMS
    _, home, away, _ = fixture_context(match)
    assert team in (home, away)


@pytest.mark.parametrize("match", sorted(DEFENSE_ADJUST))
def test_defense_adjust_targets_a_team_playing_that_match(match: int) -> None:
    _, home, away, _ = fixture_context(match)
    for team, factor in DEFENSE_ADJUST[match].items():
        assert team in TEAMS
        assert team in (home, away)
        # The hook exists to make a side concede more, never fewer.
        assert factor > 1.0


@pytest.mark.parametrize(
    "table", [LINEUP_OUT, SUSPENDED], ids=["lineup_out", "suspended"]
)
def test_availability_lists_are_non_empty_unique_names(
    table: dict[int, list[str]],
) -> None:
    for match, names in table.items():
        assert names, f"empty entry for match {match}"
        assert len(set(names)) == len(names), f"duplicate name for match {match}"


# --------------------------------------------------------------------------- tilts


@pytest.mark.parametrize("table", [ATTACK, DEFENSE], ids=["attack", "defense"])
def test_style_tilts_cover_every_team_within_the_clamp(table: dict[str, float]) -> None:
    """The blend of qualifying and 5-year priors must stay inside the documented clamp."""
    assert set(table) == set(TEAMS)
    for team, value in table.items():
        assert TILT_MIN <= value <= TILT_MAX, f"{team} tilt {value} outside clamp"


# --------------------------------------------------------------------------- picks


def test_picks_cover_every_played_match() -> None:
    """Grading only scores matches with both a pick and a result."""
    assert set(PICKS) == set(PLAYED)


@pytest.mark.parametrize("match", sorted(PICKS))
def test_pick_shape_is_scoreline_plus_scorer(match: int) -> None:
    (home_goals, away_goals), scorer, *rest = PICKS[match]
    for goals in (home_goals, away_goals):
        assert isinstance(goals, int) and not isinstance(goals, bool)
        assert goals >= 0
    assert isinstance(scorer, str)
    assert scorer.strip() == scorer and scorer
    assert len(rest) <= 2


@pytest.mark.parametrize("match", sorted(set(PICKS) & set(confirmed_bracket())))
def test_knockout_draw_pick_declares_who_advances(match: int) -> None:
    """A knockout tie has no draw outcome, so a level scoreline is unscoreable
    unless the pick also names the side going through on penalties."""
    (home_goals, away_goals), _, *rest = PICKS[match]
    if home_goals != away_goals:
        return
    assert len(rest) == 2, f"match {match} picks a draw without an advancing team"
    resolution, declared = rest
    assert resolution in set(ACTUAL_RESOLUTION.values())
    _, home, away, _ = fixture_context(match)
    assert declared in (home, away)


# ------------------------------------------------------------------------- exports


def test_dataset_exports_everything_it_advertises() -> None:
    """__all__ is the public surface; a name listed but not imported breaks
    `from wc2026.dataset import X` for consumers."""
    missing = [name for name in dataset.__all__ if not hasattr(dataset, name)]
    assert missing == []


def test_dataset_all_has_no_duplicates() -> None:
    assert len(set(dataset.__all__)) == len(dataset.__all__)
