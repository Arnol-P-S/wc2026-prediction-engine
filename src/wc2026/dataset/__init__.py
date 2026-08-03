"""The frozen 2026 World Cup dataset.

Everything the engine reads lives here and nothing here imports the engine, so the
dataset can be inspected, diffed or replaced on its own. Sub-modules are grouped by
what the data *is* rather than when it arrived:

    teams      Elo, FIFA rank, group, host nations
    players    scorer pools: talisman, backup, set-piece threat, penalty taker
    fixtures   the 72 group-stage matches
    knockout   bracket structure plus the pairings once they were confirmed
    results    final scorelines, scorers, and how each knockout tie was decided
    picks      the predictions that were actually submitted, frozen for grading
    market     de-vigged bookmaker probabilities, totals, anytime-scorer lines
    matchday   per-match overlays: availability, leans, research notes
    tilts      attack and defence style multipliers
    history    verified 2021-2025 priors and the blend that derives the tilts

Sources: eloratings.net, the FIFA ranking API (June 11, 2026 release), Wikipedia,
ESPN and FIFA schedules, official squad lists, and bookmaker odds captured through
the tournament. Per-match provenance is in research/.
"""

from __future__ import annotations

from wc2026.dataset.fixtures import FIXTURES
from wc2026.dataset.history import INTL_GPG, PLAYER_SCORING
from wc2026.dataset.knockout import (
    CONFIRMED_FINALS,
    CONFIRMED_QF,
    CONFIRMED_R16,
    CONFIRMED_R32,
    CONFIRMED_SF,
    FINAL,
    KO_HOST,
    KO_SCHEDULE,
    QF,
    R16,
    R32,
    SF,
)
from wc2026.dataset.market import MARKET, SCORER_MARKET, TOTALS, VERIFIED_MARKET
from wc2026.dataset.matchday import (
    DEFENSE_ADJUST,
    LINEUP_IN,
    LINEUP_OUT,
    MATCH_NOTES,
    MATCH_SCORER_LEAN,
    SUSPENDED,
)
from wc2026.dataset.picks import PICKS
from wc2026.dataset.players import (
    EXTRA_SCORERS,
    SCORER_ALTS,
    SCORER_BACKUP,
    SCORERS,
    SET_PIECE_THREAT,
)
from wc2026.dataset.results import (
    ACTUAL_RESOLUTION,
    ACTUAL_SCORERS,
    ACTUAL_WINNER,
    PLAYED,
)
from wc2026.dataset.teams import HOST_COUNTRY, TEAMS
from wc2026.dataset.tilts import ATTACK, ATTACK_QUAL, DEFENSE, DEFENSE_QUAL

__all__ = [
    "ACTUAL_RESOLUTION",
    "ACTUAL_SCORERS",
    "ACTUAL_WINNER",
    "ATTACK",
    "ATTACK_QUAL",
    "CONFIRMED_FINALS",
    "CONFIRMED_QF",
    "CONFIRMED_R16",
    "CONFIRMED_R32",
    "CONFIRMED_SF",
    "DEFENSE",
    "DEFENSE_ADJUST",
    "DEFENSE_QUAL",
    "EXTRA_SCORERS",
    "FINAL",
    "FIXTURES",
    "HOST_COUNTRY",
    "INTL_GPG",
    "KO_HOST",
    "KO_SCHEDULE",
    "LINEUP_IN",
    "LINEUP_OUT",
    "MARKET",
    "MATCH_NOTES",
    "MATCH_SCORER_LEAN",
    "PICKS",
    "PLAYED",
    "PLAYER_SCORING",
    "QF",
    "R16",
    "R32",
    "SCORERS",
    "SCORER_ALTS",
    "SCORER_BACKUP",
    "SCORER_MARKET",
    "SET_PIECE_THREAT",
    "SF",
    "SUSPENDED",
    "TEAMS",
    "TOTALS",
    "VERIFIED_MARKET",
]
