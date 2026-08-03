"""Score submitted picks against results and measure how well calibrated they were.

Two separate questions are answered here. Points say how the picks did under the
game's rules. Ranked probability score, Brier score and log loss say how good the
underlying probabilities were, independently of whether a pick happened to land.
"""

from __future__ import annotations

import math
from functools import cache

from wc2026.bracket import confirmed_bracket
from wc2026.dataset import (
    ACTUAL_RESOLUTION,
    ACTUAL_SCORERS,
    ACTUAL_WINNER,
    FIXTURES,
    KO_HOST,
    KO_SCHEDULE,
    PICKS,
    PLAYED,
    R32,
)
from wc2026.model import EXACT_SCORE_POINTS, RESULT_POINTS
from wc2026.predict import predict_fixture

SCORER_POINTS = 10
RESOLUTION_POINTS = 10
"""A knockout tie also pays for calling the finish: normal time, extra time or
penalties."""

OUTCOMES = ("H", "D", "A")
DEFAULT_KO_HOST = "USA"


def result_bucket(home_goals: int, away_goals: int) -> str:
    if home_goals > away_goals:
        return "H"
    return "D" if home_goals == away_goals else "A"


def ranked_probability_score(probs: dict[str, float], actual: str) -> float:
    """RPS over the ordered outcome home < draw < away.

    The primary metric here. Football results are ordinal, and RPS is the proper
    score that respects that: predicting an away win when the home side wins is
    penalised more heavily than predicting a draw. Brier treats all three misses
    alike and so understates a badly wrong call. Constantinou and Fenton (2012)
    make the case for it as the standard football metric.
    """
    cumulative_p = cumulative_actual = total = 0.0
    for outcome in OUTCOMES[:-1]:  # the final cumulative term is always zero
        cumulative_p += probs[outcome]
        cumulative_actual += 1.0 if outcome == actual else 0.0
        total += (cumulative_p - cumulative_actual) ** 2
    return total / (len(OUTCOMES) - 1)


def brier_score(probs: dict[str, float], actual: str) -> float:
    """Sum of squared errors across the three outcomes."""
    return sum((probs[b] - (1.0 if b == actual else 0.0)) ** 2 for b in probs)


def log_loss(probs: dict[str, float], actual: str) -> float:
    """Negative log of the probability given to what actually happened.

    Harshest on confident wrong calls. Clipped so a zero cannot blow up.
    """
    return -math.log(max(probs[actual], 1e-15))


def normalise_name(name: str) -> str:
    """Loosen a player name so hyphen, accent and spacing variants still match."""
    return name.lower().replace("-", " ").replace(".", "").strip()


def scorer_hit(pick: str, actual_scorers: list[str], score: tuple[int, int]) -> bool:
    """True if the named player scored, or if 'No Goal Scorers' was called on a 0-0."""
    if pick.startswith("No Goal"):
        return score == (0, 0)
    picked = normalise_name(pick)
    return any(
        picked in normalise_name(s) or normalise_name(s) in picked for s in actual_scorers
    )


@cache
def _bracket() -> dict[int, tuple[str, str]]:
    """The confirmed bracket, built once. Grading calls this twice per match."""
    return confirmed_bracket()


def fixture_context(match: int) -> tuple[str, str, str, str]:
    """(date, home, away, venue country) for any match, group stage or knockout."""
    fixture = next((f for f in FIXTURES if f[0] == match), None)
    if fixture is not None:
        _, date, home, away, _, _, country = fixture
        return date, home, away, country
    home, away = _bracket()[match]
    date = KO_SCHEDULE.get(match, ("", ""))[0]
    country = next(
        (c for m, _, _, c in R32 if m == match), KO_HOST.get(match, DEFAULT_KO_HOST)
    )
    return date, home, away, country


def advancing(home: str, away: str, hg: int, ag: int, declared: str | None) -> str | None:
    """Who goes through: the winner on the night, else the declared shootout winner."""
    if hg > ag:
        return home
    if ag > hg:
        return away
    return declared


def grade_match(match: int) -> dict[str, object] | None:
    """Score one match, or None if it has no submitted pick or no result yet."""
    pick = PICKS.get(match)
    actual = PLAYED.get(match)
    if pick is None or actual is None:
        return None
    date, home, away, country = fixture_context(match)
    # Group picks are (scoreline, scorer). Knockout picks add the finish-time call
    # and, when the pick is a draw, the team named to advance on penalties.
    (pick_h, pick_a), scorer, *rest = pick
    resolution_pick = rest[0] if rest else None
    declared_winner = rest[1] if len(rest) > 1 else None

    if match in _bracket():
        # Knockout result and exact score are judged on who advances, not the
        # 90-minute scoreline, so a 1-1 pick can still be exactly right.
        predicted = advancing(home, away, pick_h, pick_a, declared_winner)
        happened = advancing(home, away, *actual, ACTUAL_WINNER.get(match))
        outcome_hit = predicted is not None and predicted == happened
        exact_hit = (pick_h, pick_a) == actual and outcome_hit
    else:
        exact_hit = (pick_h, pick_a) == actual
        outcome_hit = result_bucket(pick_h, pick_a) == result_bucket(*actual)

    points = EXACT_SCORE_POINTS if exact_hit else RESULT_POINTS if outcome_hit else 0
    scorers = ACTUAL_SCORERS.get(match, [])
    hit_scorer = scorer_hit(scorer, scorers, actual)
    if hit_scorer:
        points += SCORER_POINTS
    resolution_actual = ACTUAL_RESOLUTION.get(match)
    resolution_hit = (
        resolution_pick is not None
        and resolution_actual is not None
        and resolution_pick == resolution_actual
    )
    if resolution_hit:
        points += RESOLUTION_POINTS

    pred = predict_fixture(match, home, away, country)
    probs = {"H": pred.p_home, "D": pred.p_draw, "A": pred.p_away}
    bucket = result_bucket(*actual)
    return {
        "match": match,
        "date": date,
        "fixture": f"{home} vs {away}",
        "pick": f"{pick_h}-{pick_a}",
        "scorer_pick": scorer,
        "actual": f"{actual[0]}-{actual[1]}",
        "actual_scorers": "; ".join(scorers),
        "res_pick": resolution_pick or "",
        "res_actual": resolution_actual or "",
        "outcome_hit": int(outcome_hit),
        "exact_hit": int(exact_hit),
        "scorer_hit": int(hit_scorer),
        "res_hit": int(resolution_hit),
        "points": points,
        "p_predicted_bucket": round(probs[bucket], 3),
        "brier": round(brier_score(probs, bucket), 3),
        "rps": round(ranked_probability_score(probs, bucket), 3),
        "logloss": round(log_loss(probs, bucket), 3),
    }


def grade_all() -> list[dict[str, object]]:
    """Every gradable match, in match order."""
    return [row for m in sorted(PLAYED) if (row := grade_match(m))]


def summarise(rows: list[dict[str, object]]) -> dict[str, float]:
    """Headline totals and mean calibration scores across graded matches."""
    n = len(rows)
    if not n:
        return {}
    return {
        "matches": n,
        "points": sum(int(r["points"]) for r in rows),
        "exact": sum(int(r["exact_hit"]) for r in rows),
        "outcomes": sum(int(r["outcome_hit"]) for r in rows),
        "scorers": sum(int(r["scorer_hit"]) for r in rows),
        "resolutions": sum(int(r["res_hit"]) for r in rows),
        "resolutions_graded": sum(1 for r in rows if r["res_pick"]),
        "rps": sum(float(r["rps"]) for r in rows) / n,
        "brier": sum(float(r["brier"]) for r in rows) / n,
        "logloss": sum(float(r["logloss"]) for r in rows) / n,
    }
