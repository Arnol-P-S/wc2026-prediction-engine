"""Shared text and formatting helpers used by more than one sheet."""

from __future__ import annotations

from wc2026.dataset import INTL_GPG
from wc2026.excel.style import AMBER, GREEN, GREY_TEXT
from wc2026.model import Prediction

HORIZON_DAYS = 3
CONTESTABLE_THRESHOLD = 0.62
"""Below this, the favourite is short enough that the result is genuinely open."""

PICK_DISCIPLINE = (
    "Submit the engine pick as it stands. Across the tournament, every override of the "
    "calibrated scoreline cost points on balance, and exact scores are where the "
    "separation is. Only deviate on confirmed team news. On a knockout tie, pair a "
    "decisive scoreline with Normal Time and a draw pick with Penalties, so the exact "
    "score and the finish call land together."
)

KNOCKOUT_NOTE = (
    "Submit the engine pick as it stands, including the named advancing team and the "
    "finish time. In a knockout, the result and exact-score points are scored on who "
    "advances, not the 90-minute score. Finish rule: a decisive pick pairs with Normal "
    "Time, which is the highest-expected-value call on its own; a draw pick pairs with "
    "Penalties, because the draw pick already says the tie goes past 90 minutes. Only "
    "deviate on confirmed team news."
)


def scoring_rate(name: str) -> str:
    """Verified international goals per game for a listed candidate, if known."""
    player = name.split(" (")[0]
    rate = INTL_GPG.get(player)
    return f"  [{rate:.2f} g/g]" if rate is not None else ""


def options_text(options: list[tuple[str, float]]) -> str:
    """Ranked scorer candidates with both the model probability and the raw rate."""
    return "\n".join(
        f"{i + 1}. {name}  {p:.0%}{scoring_rate(name)}"
        for i, (name, p) in enumerate(options)
    )


def alts_text(pred: Prediction) -> str:
    return "\n".join(f"{h}-{a}  (EV {ev:.1f})" for (h, a), ev in pred.top_scores)


def differential_flag(
    pred: Prediction, score: tuple[int, int] | None = None
) -> tuple[str, str, str]:
    """How contrarian the pick is against a field that mostly backs the favourite.

    This reads the crowd, it does not change the model. HIGH marks the picks that
    both carry value and diverge from the consensus; CHALK marks the consensus
    picks. `score` overrides the prediction's own pick where a sheet uses the
    knockout picker instead.
    """
    p_home, _, p_away = pred.p_home, pred.p_draw, pred.p_away
    home_goals, away_goals = score if score is not None else pred.score
    pick_bucket = (
        "H" if home_goals > away_goals else "A" if away_goals > home_goals else "D"
    )
    favourite_bucket = "H" if p_home >= p_away else "A"
    if pick_bucket == "D":
        return "HIGH", "model picks the draw; the field backs a winner", GREEN
    if pick_bucket != favourite_bucket:
        return "HIGH", "model backs the underdog against the field", GREEN
    if max(p_home, p_away) < CONTESTABLE_THRESHOLD:
        return "LIVE", "favourite pick, but the result is genuinely contestable", AMBER
    return "CHALK", "heavy favourite, the consensus pick", GREY_TEXT
