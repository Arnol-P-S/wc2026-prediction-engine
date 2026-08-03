"""Tests for wc2026.scorers, driven by the frozen tournament dataset.

Every fixture, pool and market line used here is real, so a change to the dataset
that breaks an assumption stated below should fail loudly rather than silently
re-rank a scorer pick.
"""

from __future__ import annotations

import functools
import math

import pytest

from wc2026.bracket import confirmed_bracket
from wc2026.dataset import (
    EXTRA_SCORERS,
    LINEUP_IN,
    MATCH_SCORER_LEAN,
    PLAYER_SCORING,
    SCORER_BACKUP,
    SCORER_MARKET,
    SCORERS,
    SET_PIECE_THREAT,
)
from wc2026.grading import fixture_context
from wc2026.model import SCORER_MARKET_WEIGHT, Prediction
from wc2026.predict import predict_fixture
from wc2026.scorers import (
    NO_SCORER_OPTION,
    ROLE_SHARES,
    goal_shares,
    scorer_options,
    scorer_pick,
    team_pool,
    team_scorer,
    unavailable,
)

ALL_MATCHES: tuple[int, ...] = tuple(range(1, 73)) + tuple(sorted(confirmed_bracket()))


@functools.cache
def fixture_prediction(match: int) -> tuple[str, str, Prediction]:
    """(home, away, prediction) for any played match, group stage or knockout."""
    _, home, away, country = fixture_context(match)
    return home, away, predict_fixture(match, home, away, country)


def share_ratios(team: str, match: int | None = None) -> dict[str, float]:
    """Each pool member's scaled share divided by its unscaled role share.

    A ratio above 1.0 means the player's verified scoring rate pulled goal mass
    toward him, below 1.0 that it pushed mass away.
    """
    pool = team_pool(team, match)
    return {
        name: share / base
        for name, share, base in zip(pool, goal_shares(pool), ROLE_SHARES, strict=False)
    }


# --------------------------------------------------------------------------- pool


@pytest.mark.parametrize(
    ("team", "match"),
    [
        ("Japan", None),
        ("Netherlands", None),
        ("USA", 4),  # match lean
        ("USA", 59),  # surprise starter
        ("Paraguay", 60),  # backup suspended, lead unaffected
    ],
)
def test_team_pool_leads_with_the_match_lead_scorer(team: str, match: int | None) -> None:
    assert team_pool(team, match)[0] == team_scorer(team, match)


def test_team_pool_follows_slot_priority() -> None:
    # The Netherlands is the clean case: lead, set-piece threat, backup and extras
    # are four distinct players, so the priority order is directly observable.
    pool = team_pool("Netherlands", None)
    assert pool.index(SCORERS["Netherlands"]) < pool.index(
        SET_PIECE_THREAT["Netherlands"]
    )
    assert pool.index(SET_PIECE_THREAT["Netherlands"]) < pool.index(
        SCORER_BACKUP["Netherlands"]
    )
    assert pool.index(SCORER_BACKUP["Netherlands"]) < pool.index(
        EXTRA_SCORERS["Netherlands"][0]
    )


@pytest.mark.parametrize("team", ["Scotland", "Belgium", "Iraq"])
def test_team_pool_lists_a_repeated_name_once(team: str) -> None:
    # These three name the same player as talisman and set-piece threat; a duplicate
    # would hand him two role shares and double-count his goal mass.
    assert SET_PIECE_THREAT[team] == SCORERS[team]
    pool = team_pool(team, None)
    assert pool.count(SCORERS[team]) == 1


def test_every_team_pool_is_unique_and_fits_the_role_shares() -> None:
    for team in SCORERS:
        pool = team_pool(team, None)
        assert pool, f"{team} has no scorer candidates"
        assert len(pool) == len(set(pool)), f"{team} pool repeats a name"
        # goal_shares zips strictly against ROLE_SHARES, so an over-long pool raises.
        assert len(pool) <= len(ROLE_SHARES), f"{team} pool exceeds the role shares"


def test_team_pool_truncates_the_lowest_priority_extras() -> None:
    # Japan lists more candidates than there are slots, so the last extra is cut.
    pool = team_pool("Japan", None)
    assert len(pool) == len(ROLE_SHARES)
    assert "Junya Ito" in EXTRA_SCORERS["Japan"]
    assert "Junya Ito" not in pool


@pytest.mark.parametrize(
    ("match", "team", "player"),
    [
        (36, "Japan", "Takefusa Kubo"),  # LINEUP_OUT, knee injury
        (55, "Germany", "Kai Havertz"),  # LINEUP_OUT, dead-rubber rotation
        (60, "Paraguay", "Miguel Almiron"),  # SUSPENDED, red card in M32
        (94, "USA", "Folarin Balogun"),  # SUSPENDED, red card in M81
    ],
)
def test_team_pool_drops_unavailable_players(match: int, team: str, player: str) -> None:
    assert player in unavailable(match)
    assert player in team_pool(team, None), "premise: he is a standing pool member"
    assert player not in team_pool(team, match)


def test_unavailable_merges_injuries_and_card_bans() -> None:
    # M53 is the one match carrying both a rotation list and a card ban.
    out = unavailable(53)
    assert "Raul Jimenez" in out  # LINEUP_OUT
    assert "Pavel Sulc" in out  # SUSPENDED
    assert unavailable(None) == set()


# ------------------------------------------------------------------- lead scorer


def test_lineup_in_outranks_lean_and_standing_scorer() -> None:
    # M59: Pepi confirmed to start, the researched lean (Pulisic) was rested, and
    # Balogun is the standing talisman. All three branches are live at once.
    assert LINEUP_IN[59] == ("Ricardo Pepi", "USA")
    assert MATCH_SCORER_LEAN[59][0] == "Christian Pulisic"
    assert SCORERS["USA"] == "Folarin Balogun"
    assert team_scorer("USA", 59) == "Ricardo Pepi"


def test_lean_outranks_standing_scorer() -> None:
    assert MATCH_SCORER_LEAN[4] == ("Christian Pulisic", "USA")
    assert SCORERS["USA"] == "Folarin Balogun"
    assert team_scorer("USA", 4) == "Christian Pulisic"


@pytest.mark.parametrize(
    ("team", "match"),
    [
        ("Paraguay", 4),  # the lean on this match belongs to USA
        ("Belgium", 94),  # the surprise starter on this match belongs to USA
        ("USA", None),  # no match, so no overlay at all
    ],
)
def test_team_scorer_falls_back_to_the_standing_talisman(
    team: str, match: int | None
) -> None:
    assert team_scorer(team, match) == SCORERS[team]


# ------------------------------------------------------------------- goal shares


def test_goal_shares_size_positivity_and_total() -> None:
    for team in SCORERS:
        pool = team_pool(team, None)
        shares = goal_shares(pool)
        assert len(shares) == len(pool)
        assert all(share > 0 for share in shares), f"{team} has a non-scoring candidate"
        # Preserving the total keeps the team's goal mass, and therefore the implied
        # probability of 0-0, untouched by the per-player scaling.
        assert sum(shares) == pytest.approx(sum(ROLE_SHARES[: len(pool)])), team


def test_goal_shares_move_mass_toward_the_higher_rate_scorer() -> None:
    pool = team_pool("Japan", None)
    shares = goal_shares(pool)
    ueda, itakura = pool.index("Ayase Ueda"), pool.index("Ko Itakura")
    assert PLAYER_SCORING["Ayase Ueda"] > 1.0 > PLAYER_SCORING["Ko Itakura"]
    assert shares[ueda] > ROLE_SHARES[ueda]
    assert shares[itakura] < ROLE_SHARES[itakura]


def test_goal_share_ratios_rank_by_player_scoring() -> None:
    ratios = share_ratios("Japan")
    ordered = ["Ayase Ueda", "Takefusa Kubo", "Kaoru Mitoma", "Ko Itakura"]
    rates = [PLAYER_SCORING[name] for name in ordered]
    assert rates == sorted(rates, reverse=True), "premise: rates descend in this order"
    gains = [ratios[name] for name in ordered]
    assert gains == sorted(gains, reverse=True)


def test_goal_shares_default_an_unrated_player_to_one() -> None:
    # Maeda has no verified rate, so he is scaled as an exactly average scorer.
    assert "Daizen Maeda" not in PLAYER_SCORING
    ratios = share_ratios("Japan")
    assert ratios["Daizen Maeda"] / ratios["Takefusa Kubo"] == pytest.approx(
        1.0 / PLAYER_SCORING["Takefusa Kubo"]
    )


# ---------------------------------------------------------------------- options


def test_scorer_options_never_go_one_sided() -> None:
    for match in ALL_MATCHES:
        home, away, pred = fixture_prediction(match)
        labels = [name for name, _ in scorer_options(home, away, pred, match)]
        assert any(name.endswith(f"({home})") for name in labels), f"M{match} lost {home}"
        assert any(name.endswith(f"({away})") for name in labels), f"M{match} lost {away}"


def test_scorer_options_always_offer_the_goalless_call() -> None:
    for match in ALL_MATCHES:
        home, away, pred = fixture_prediction(match)
        options = dict(scorer_options(home, away, pred, match))
        assert NO_SCORER_OPTION in options
        # The goalless option is the Poisson chance of no goal at all, which is why
        # it stays comparable with the per-player anytime-scorer probabilities.
        assert options[NO_SCORER_OPTION] == pytest.approx(math.exp(-sum(pred.lambdas)))


def test_scorer_options_are_probabilities_sorted_descending() -> None:
    for match in ALL_MATCHES:
        home, away, pred = fixture_prediction(match)
        options = scorer_options(home, away, pred, match)
        probs = [prob for _, prob in options]
        assert all(0.0 < prob < 1.0 for prob in probs), f"M{match} left probability space"
        assert probs == sorted(probs, reverse=True), f"M{match} is out of rank order"
        assert len(options) <= 7


def test_scorer_options_honour_a_smaller_top_n() -> None:
    home, away, pred = fixture_prediction(61)
    options = scorer_options(home, away, pred, 61, top_n=3)
    labels = [name for name, _ in options]
    assert len(options) == 3
    # One candidate per side plus the goalless call: the underdog is never squeezed
    # out by a global ranking.
    assert sum(name.endswith(f"({home})") for name in labels) == 1
    assert sum(name.endswith(f"({away})") for name in labels) == 1
    assert NO_SCORER_OPTION in labels


@pytest.mark.parametrize(
    ("match", "player", "team"),
    [
        (94, "Folarin Balogun", "USA"),  # suspended
        (36, "Takefusa Kubo", "Japan"),  # injured
    ],
)
def test_scorer_options_exclude_unavailable_players(
    match: int, player: str, team: str
) -> None:
    home, away, pred = fixture_prediction(match)
    labels = [name for name, _ in scorer_options(home, away, pred, match)]
    assert f"{player} ({team})" not in labels
    assert f"{player} ({team})" in [
        name for name, _ in scorer_options(home, away, pred, None)
    ]


@pytest.mark.parametrize(
    ("player", "team"),
    [
        ("Kylian Mbappe", "France"),  # market shorter than the model
        ("Ousmane Dembele", "France"),  # market longer than the model
        ("Erling Haaland", "Norway"),
        ("Alexander Sorloth", "Norway"),
    ],
)
def test_scorer_options_blend_toward_the_anytime_scorer_line(
    player: str, team: str
) -> None:
    # M61 has no availability overlay, so passing match=None gives the same pools
    # and isolates the pure model probability from the market-anchored one.
    home, away, pred = fixture_prediction(61)
    label = f"{player} ({team})"
    model_p = dict(scorer_options(home, away, pred, None))[label]
    blended = dict(scorer_options(home, away, pred, 61))[label]
    line = SCORER_MARKET[61][player]
    assert min(model_p, line) < blended < max(model_p, line)
    assert (blended - model_p) / (line - model_p) == pytest.approx(SCORER_MARKET_WEIGHT)


def test_scorer_options_leave_unpriced_players_on_the_model() -> None:
    # Laporte has no line on the M64 card, so he must survive on the model alone
    # rather than collapse toward zero and drop out of a market-anchored ranking.
    home, away, pred = fixture_prediction(64)
    assert "Aymeric Laporte" not in SCORER_MARKET[64]
    label = "Aymeric Laporte (Spain)"
    anchored = dict(scorer_options(home, away, pred, 64))
    assert anchored[label] == dict(scorer_options(home, away, pred, None))[label]


def test_scorer_pick_is_the_top_ranked_option() -> None:
    for match in ALL_MATCHES:
        home, away, pred = fixture_prediction(match)
        assert (
            scorer_pick(home, away, pred, match)
            == scorer_options(home, away, pred, match)[0]
        )
