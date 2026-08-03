"""Worksheet builders, grouped by what the reader uses them for.

`picks` holds the action sheets, the ones you read before submitting. `summary`
holds the reference sheets: what was graded, what the engine thought, and the
inputs behind it. `common` holds the text helpers both sides share.
"""

from __future__ import annotations

from wc2026.excel.sheets.common import (
    alts_text,
    differential_flag,
    options_text,
    scoring_rate,
)
from wc2026.excel.sheets.picks import (
    all_picks_sheet,
    guide_sheet,
    knockout_picks_sheet,
    next_matches_sheet,
)
from wc2026.excel.sheets.summary import (
    analysis_sheet,
    bracket_sheet,
    groups_sheet,
    ratings_sheet,
    results_sheet,
)

__all__ = [
    "all_picks_sheet",
    "alts_text",
    "analysis_sheet",
    "bracket_sheet",
    "differential_flag",
    "groups_sheet",
    "guide_sheet",
    "knockout_picks_sheet",
    "next_matches_sheet",
    "options_text",
    "ratings_sheet",
    "results_sheet",
    "scoring_rate",
]
