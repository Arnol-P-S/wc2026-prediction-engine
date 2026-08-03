"""Turn a fixture into a prediction by feeding dataset inputs to the model."""

from __future__ import annotations

from wc2026.dataset import (
    ATTACK,
    DEFENSE,
    DEFENSE_ADJUST,
    HOST_COUNTRY,
    MARKET,
    TEAMS,
    TOTALS,
    VERIFIED_MARKET,
)
from wc2026.model import (
    HOST_ELO_BONUS,
    MARKET_WEIGHT_EARLY,
    MARKET_WEIGHT_VERIFIED,
    Prediction,
    build_prediction,
    goal_lambdas,
)

DEFENSE_CLAMP = (0.8, 1.35)
"""Bounds on a team's effective concession multiplier. A single confirmed absence
should tilt a match, not decide it."""

STYLE_DRIFT_CLAMP = (0.85, 1.15)
"""When no market total is available, style tilts may move the expected goal total
by at most this much. Two attacking sides should produce more goals, but the tilts
are a nudge on top of the rating, not a replacement for it."""


def market_weight(match: int) -> float:
    """Heavier weight for two-source lines, lighter for single-source ones."""
    return MARKET_WEIGHT_VERIFIED if match in VERIFIED_MARKET else MARKET_WEIGHT_EARLY


def team_elo(team: str, venue_country: str) -> float:
    """Elo for a team, with the host bonus applied when it plays at home."""
    bonus = HOST_ELO_BONUS if HOST_COUNTRY.get(team) == venue_country else 0.0
    return TEAMS[team][0] + bonus


def apply_style_tilts(
    home: str,
    away: str,
    lh: float,
    la: float,
    *,
    mu_fixed: bool,
    def_home: float = 1.0,
    def_away: float = 1.0,
) -> tuple[float, float]:
    """Adjust goal rates for how each side plays, not just how strong it is.

    A team's attack tilt scales the goals it scores and the opponent's defence tilt
    scales what it concedes. When a bookmaker total has already fixed the expected
    goals (`mu_fixed`), only the split between the sides moves; otherwise the total
    may drift within STYLE_DRIFT_CLAMP.

    `def_home` and `def_away` are per-match DEFENSE_ADJUST factors above 1.0 for a
    confirmed centre-back or keeper absence.
    """
    lo, hi = DEFENSE_CLAMP
    d_home = max(lo, min(hi, DEFENSE.get(home, 1.0) * def_home))
    d_away = max(lo, min(hi, DEFENSE.get(away, 1.0) * def_away))
    tilted_home = lh * ATTACK.get(home, 1.0) * d_away
    tilted_away = la * ATTACK.get(away, 1.0) * d_home
    mu_old, mu_new = lh + la, tilted_home + tilted_away
    if mu_fixed:
        scale = mu_old / mu_new
    else:
        drift_lo, drift_hi = STYLE_DRIFT_CLAMP
        scale = max(drift_lo, min(drift_hi, mu_new / mu_old)) * mu_old / mu_new
    return tilted_home * scale, tilted_away * scale


def predict_fixture(match: int, home: str, away: str, venue_country: str) -> Prediction:
    """Full prediction for one match, using every input available for it."""
    lh, la = goal_lambdas(
        team_elo(home, venue_country), team_elo(away, venue_country), TOTALS.get(match)
    )
    adjust = DEFENSE_ADJUST.get(match, {})
    lh, la = apply_style_tilts(
        home,
        away,
        lh,
        la,
        mu_fixed=match in TOTALS,
        def_home=adjust.get(home, 1.0),
        def_away=adjust.get(away, 1.0),
    )
    return build_prediction((lh, la), MARKET.get(match), market_weight(match))


def result_label(score: tuple[int, int], home: str, away: str) -> str:
    if score[0] > score[1]:
        return f"{home} win"
    return "Draw" if score[0] == score[1] else f"{away} win"
