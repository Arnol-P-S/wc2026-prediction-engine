"""Attack and defence style multipliers.

A team's rating says how likely it is to win; these say how it gets there. The
qualifying-only fit (_QUAL) is blended with the verified 2021-2025 competitive
record from `history`, weighted by verified sample size. Values above 1.0 on attack
mean a team scores more than its rating implies; above 1.0 on defence means it
concedes more."""

from __future__ import annotations

from wc2026.dataset.history import ATTACK_5YR, DEFENSE_5YR, TEAM_DATA_WEIGHT

# Style tilts fitted from qualifying GF/GA (1.0 = confederation average).
# ATTACK > 1 scores more than rating implies; DEFENSE > 1 concedes more (leaky).
# RETAINED as the qualifying-only signal; the engine reads the BLENDED ATTACK/DEFENSE
# built below (qualifying tilt blended with verified 2021-2025 history). Never deleted.
ATTACK_QUAL: dict[str, float] = {
    "Mexico": 0.998,
    "South Africa": 0.846,
    "South Korea": 1.103,
    "Czechia": 0.895,
    "Canada": 0.909,
    "Bosnia": 0.87,
    "Qatar": 1.017,
    "Switzerland": 0.912,
    "Brazil": 1.041,
    "Morocco": 1.146,
    "Haiti": 0.965,
    "Scotland": 0.879,
    "USA": 1.028,
    "Paraguay": 0.8,
    "Australia": 0.986,
    "Turkey": 1.005,
    "Germany": 0.975,
    "Curacao": 1.16,
    "Ivory Coast": 1.092,
    "Ecuador": 0.8,
    "Netherlands": 1.096,
    "Japan": 1.25,
    "Sweden": 0.8,
    "Tunisia": 1.025,
    "Belgium": 1.136,
    "Egypt": 0.977,
    "Iran": 1.075,
    "New Zealand": 1.0,
    "Spain": 1.117,
    "Cape Verde": 0.874,
    "Saudi Arabia": 0.8,
    "Uruguay": 0.996,
    "France": 0.975,
    "Senegal": 1.025,
    "Iraq": 0.8,
    "Norway": 1.25,
    "Argentina": 1.183,
    "Algeria": 1.07,
    "Austria": 0.99,
    "Jordan": 0.986,
    "Portugal": 1.09,
    "DR Congo": 0.846,
    "Uzbekistan": 0.923,
    "Colombia": 1.124,
    "England": 0.99,
    "Croatia": 1.076,
    "Ghana": 1.048,
    "Panama": 0.965,
}


DEFENSE_QUAL: dict[str, float] = {
    "Mexico": 0.847,
    "South Africa": 1.25,
    "South Korea": 0.882,
    "Czechia": 1.108,
    "Canada": 0.847,
    "Bosnia": 1.036,
    "Qatar": 1.25,
    "Switzerland": 0.8,
    "Brazil": 1.19,
    "Morocco": 0.8,
    "Haiti": 1.134,
    "Scotland": 1.196,
    "USA": 1.216,
    "Paraguay": 0.913,
    "Australia": 0.882,
    "Turkey": 1.25,
    "Germany": 0.8,
    "Curacao": 0.802,
    "Ivory Coast": 0.8,
    "Ecuador": 0.8,
    "Netherlands": 0.8,
    "Japan": 0.8,
    "Sweden": 1.25,
    "Tunisia": 0.8,
    "Belgium": 1.036,
    "Egypt": 0.8,
    "Iran": 0.943,
    "New Zealand": 1.0,
    "Spain": 0.8,
    "Cape Verde": 1.25,
    "Saudi Arabia": 0.943,
    "Uruguay": 1.0,
    "France": 0.904,
    "Senegal": 0.821,
    "Iraq": 1.0,
    "Norway": 0.876,
    "Argentina": 0.913,
    "Algeria": 1.25,
    "Austria": 0.8,
    "Jordan": 0.943,
    "Portugal": 1.196,
    "DR Congo": 1.161,
    "Uzbekistan": 0.882,
    "Colombia": 1.225,
    "England": 0.8,
    "Croatia": 0.8,
    "Ghana": 1.161,
    "Panama": 0.926,
}


# --- Blended style tilts (qualifying tilt + verified 2021-2025 history) ---------------
# The engine reads ATTACK/DEFENSE. We blend the retained qualifying-only fit (_QUAL)
# with the verified 5-year multipliers from `history`, weighted per team by how
# much clean historical data exists (TEAM_DATA_WEIGHT). Nothing is discarded: a team
# with no/low history keeps its qualifying tilt; a team with a full record leans on it.
# Raw 5-year numbers and provenance live in history.py and research/history/.


def _blend_tilts(qual: dict[str, float], five_yr: dict[str, float]) -> dict[str, float]:
    blended: dict[str, float] = {}
    for team, qual_value in qual.items():
        weight = TEAM_DATA_WEIGHT.get(team, 0.0)
        hist_value = five_yr.get(team, qual_value)
        blended[team] = weight * hist_value + (1.0 - weight) * qual_value
    return blended


ATTACK: dict[str, float] = _blend_tilts(ATTACK_QUAL, ATTACK_5YR)
DEFENSE: dict[str, float] = _blend_tilts(DEFENSE_QUAL, DEFENSE_5YR)
