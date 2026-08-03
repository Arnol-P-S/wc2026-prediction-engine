"""Ranked anytime-goalscorer candidates for a match.

The scoring game pays 10 points for naming any player who scores, or for calling
"No Goal Scorers" on a goalless draw. Each team contributes a small pool built in
priority order, weighted by role, scaled by verified international scoring rates,
and anchored to the de-vigged bookmaker line wherever one exists.
"""

from __future__ import annotations

import math

from wc2026.dataset import (
    EXTRA_SCORERS,
    LINEUP_IN,
    LINEUP_OUT,
    MATCH_SCORER_LEAN,
    PLAYER_SCORING,
    SCORER_BACKUP,
    SCORER_MARKET,
    SCORERS,
    SET_PIECE_THREAT,
    SUSPENDED,
)
from wc2026.model import SCORER_MARKET_WEIGHT, Prediction

ROLE_SHARES = (0.33, 0.24, 0.18, 0.12, 0.07, 0.04, 0.02)
"""Share of a team's goals attributed to each pool slot, in priority order:
match lean or talisman, set-piece threat, talisman, backup, then the penalty taker
and scoring midfielder from EXTRA_SCORERS. The midfield and penalty slots were
added after a match where both goals came from midfielders outside a four-name
shortlist."""

NO_SCORER_OPTION = "No Goal Scorers (0-0)"


def team_scorer(team: str, match: int | None) -> str:
    """The team's lead scorer for this match: a confirmed surprise starter first,
    then a researched per-match lean, then the standing talisman."""
    if match is not None:
        surprise = LINEUP_IN.get(match)
        if surprise and surprise[1] == team:
            return surprise[0]
        lean = MATCH_SCORER_LEAN.get(match)
        if lean and lean[1] == team:
            return lean[0]
    return SCORERS[team]


def unavailable(match: int | None) -> set[str]:
    """Players confirmed out for this match, through injury, benching or cards."""
    if match is None:
        return set()
    return set(LINEUP_OUT.get(match, [])) | set(SUSPENDED.get(match, []))


def team_pool(team: str, match: int | None) -> list[str]:
    """Candidate scorers for one team, in priority order, minus anyone unavailable."""
    out = unavailable(match)
    pool: list[str] = []
    for name in (
        team_scorer(team, match),
        SET_PIECE_THREAT.get(team),
        SCORERS[team],
        SCORER_BACKUP.get(team),
        *EXTRA_SCORERS.get(team, []),
    ):
        if name and name not in pool and name not in out:
            pool.append(name)
    return pool[: len(ROLE_SHARES)]


def goal_shares(pool: list[str]) -> list[float]:
    """Role shares scaled by each player's verified scoring rate.

    PLAYER_SCORING centres on 1.0, so this shifts goal mass toward proven scorers.
    The result is renormalised back to the pool's original total, which keeps the
    team's overall scoring rate, and therefore the probability of 0-0, unchanged.
    """
    base = ROLE_SHARES[: len(pool)]
    weighted = [
        b * PLAYER_SCORING.get(name, 1.0) for name, b in zip(pool, base, strict=True)
    ]
    total_weighted = sum(weighted)
    if total_weighted <= 0:
        return list(base)
    return [w / total_weighted * sum(base) for w in weighted]


def scorer_options(
    home: str, away: str, pred: Prediction, match: int | None = None, top_n: int = 7
) -> list[tuple[str, float]]:
    """Ranked candidates across both teams, plus the goalless option.

    Both teams are guaranteed representation. Taking each side's best few rather
    than a single global ranking keeps the underdog's penalty taker and scoring
    midfielder visible, which a global top-N would bury behind the favourite.
    """
    lambdas = {home: pred.lambdas[0], away: pred.lambdas[1]}
    market = SCORER_MARKET.get(match, {}) if match is not None else {}
    per_side = max(1, (top_n - 1) // 2)
    options: list[tuple[str, float]] = []
    for team in (home, away):
        pool = team_pool(team, match)
        ranked = []
        for name, share in zip(pool, goal_shares(pool), strict=True):
            model_p = 1.0 - math.exp(-share * lambdas[team])
            line = market.get(name)
            # A bookmaker scorer line prices the confirmed XI, expected minutes,
            # penalty duty and the individual matchup, none of which a season-level
            # scoring rate can see. Blend toward it when one exists.
            prob = (
                SCORER_MARKET_WEIGHT * line + (1.0 - SCORER_MARKET_WEIGHT) * model_p
                if line is not None
                else model_p
            )
            ranked.append((f"{name} ({team})", prob))
        options += sorted(ranked, key=lambda o: o[1], reverse=True)[:per_side]
    options.append((NO_SCORER_OPTION, math.exp(-sum(pred.lambdas))))
    options.sort(key=lambda option: option[1], reverse=True)
    return options


def scorer_pick(
    home: str, away: str, pred: Prediction, match: int | None = None
) -> tuple[str, float]:
    """The single highest-probability scorer candidate."""
    return scorer_options(home, away, pred, match)[0]
