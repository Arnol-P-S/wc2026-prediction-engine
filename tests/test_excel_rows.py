"""Cover the workbook row builders directly.

Every match in the frozen dataset is played, so the Next Matches and KO
Predictions sheets both skip their entire body when the workbook is generated.
That leaves those two row builders untouched by an end-to-end build, which is
exactly how a missing import in one of them survived a full green run. These
tests call them straight, with the played-match guard bypassed.
"""

from __future__ import annotations

import pytest

from wc2026.bracket import confirmed_bracket
from wc2026.dataset import FIXTURES, KO_SCHEDULE, MARKET
from wc2026.excel.sheets.picks import (
    KO_HEADERS,
    KO_WIDTHS,
    NEXT_HEADERS,
    NEXT_WIDTHS,
    _knockout_row,
    _next_match_row,
)
from wc2026.model import best_scoreline_knockout
from wc2026.predict import predict_fixture

GROUP_SAMPLE = [f for f in FIXTURES if f[0] in (1, 17, 40, 72)]
KO_SAMPLE = [m for m in sorted(confirmed_bracket()) if m in MARKET and m in KO_SCHEDULE][
    :6
]


def test_header_and_width_lists_line_up() -> None:
    """A width list shorter than its headers silently clips the last columns."""
    assert len(NEXT_HEADERS) == len(NEXT_WIDTHS)
    assert len(KO_HEADERS) == len(KO_WIDTHS)


@pytest.mark.parametrize("fixture", GROUP_SAMPLE, ids=lambda f: f"m{f[0]}")
@pytest.mark.parametrize("awaiting", [False, True])
def test_next_match_row_shape(fixture: tuple, awaiting: bool) -> None:
    match, mdate, home, away, group, _, country = fixture
    pred = predict_fixture(match, home, away, country)
    row = _next_match_row(fixture, pred, awaiting)

    assert len(row) == len(NEXT_HEADERS)
    assert row[0] == mdate
    assert row[1] == group
    assert home in str(row[2]) and away in str(row[2])
    assert row[3] == f"{pred.score[0]}-{pred.score[1]}"
    assert all(cell is not None for cell in row)


@pytest.mark.parametrize("fixture", GROUP_SAMPLE, ids=lambda f: f"m{f[0]}")
def test_next_match_row_flags_an_awaited_result(fixture: tuple) -> None:
    """A past-date match with no result must stay visibly unresolved."""
    match, _, home, away, _, _, country = fixture
    pred = predict_fixture(match, home, away, country)

    assert _next_match_row(fixture, pred, True)[4].startswith("AWAITING RESULT")
    assert not _next_match_row(fixture, pred, False)[4].startswith("AWAITING RESULT")


@pytest.mark.parametrize("match", KO_SAMPLE, ids=lambda m: f"m{m}")
def test_knockout_row_shape(match: int) -> None:
    home, away = confirmed_bracket()[match]
    pred = predict_fixture(match, home, away, "USA")
    score = best_scoreline_knockout(pred.grid, pred.p_home, pred.p_away)
    row = _knockout_row(match, home, away, pred, score)

    assert len(row) == len(KO_HEADERS)
    assert row[0] == KO_SCHEDULE[match][0]
    assert row[3] == f"{score[0]}-{score[1]}"
    assert all(cell is not None for cell in row)


@pytest.mark.parametrize("match", KO_SAMPLE, ids=lambda m: f"m{m}")
def test_knockout_row_names_the_advancing_team(match: int) -> None:
    """Both knockout awards are scored on who advances, so the row must name them."""
    home, away = confirmed_bracket()[match]
    pred = predict_fixture(match, home, away, "USA")
    score = best_scoreline_knockout(pred.grid, pred.p_home, pred.p_away)
    row = _knockout_row(match, home, away, pred, score)
    favourite = home if pred.p_home >= pred.p_away else away

    assert favourite in row[4]


@pytest.mark.parametrize("match", KO_SAMPLE, ids=lambda m: f"m{m}")
def test_knockout_finish_call_matches_the_scoreline(match: int) -> None:
    """A draw pick pairs with penalties, a decisive pick with normal time."""
    home, away = confirmed_bracket()[match]
    pred = predict_fixture(match, home, away, "USA")
    score = best_scoreline_knockout(pred.grid, pred.p_home, pred.p_away)
    finish = _knockout_row(match, home, away, pred, score)[5]

    if score[0] == score[1]:
        assert finish.startswith("PENALTIES")
    else:
        assert finish.startswith("Normal Time")
