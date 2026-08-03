"""The action sheets: what to submit, for group matches and for knockout ties."""

from __future__ import annotations

from datetime import date, timedelta

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill

from wc2026.bracket import confirmed_bracket
from wc2026.dataset import (
    FIXTURES,
    KO_HOST,
    KO_SCHEDULE,
    MARKET,
    MATCH_NOTES,
    PLAYED,
    R32,
)
from wc2026.excel.sheets.common import (
    HORIZON_DAYS,
    KNOCKOUT_NOTE,
    PICK_DISCIPLINE,
    alts_text,
    differential_flag,
    options_text,
)
from wc2026.excel.style import (
    AMBER,
    GOLD,
    GREEN,
    NAVY,
    PLAYED_FILL,
    add_title,
    banner,
    body_cell,
    fit_height,
    set_widths,
    style_header,
)
from wc2026.model import best_scoreline_knockout, resolution_probs
from wc2026.predict import predict_fixture, result_label
from wc2026.scorers import scorer_options

GUIDE_ROWS: list[tuple[str, str]] = [
    (
        "Scoring",
        "+30 exact score | +10 correct result | +10 any correct scorer, or "
        "'No Goal Scorers' on a 0-0 | +10 knockout finish (Normal Time, Extra "
        "Time or Penalties)",
    ),
    (">> PICK DISCIPLINE <<", PICK_DISCIPLINE),
    (
        "Next Matches",
        "The action sheet: upcoming fixtures with the recommended pick, ranked "
        "scorer options, and alternative scorelines for when the model is torn.",
    ),
    (
        "KO Predictions",
        "The knockout action sheet: every confirmed tie with its scoreline, "
        "advancing team, scorer options and finish-time pick. Read the amber "
        "banner first.",
    ),
    (
        "All Picks",
        "One clean row per match: the pick and nothing else. Played matches show "
        "the actual score.",
    ),
    (
        "Results & Points",
        "Every graded pick, the points it earned, and the running total, with the "
        "Brier score alongside. Lower Brier means sharper probabilities.",
    ),
    (
        "Analysis",
        "The engine's working: win, draw and loss probabilities, the expected "
        "value of alternative scorelines, and the research note per match.",
    ),
    (
        "Projected Groups",
        "Expected final group tables. Gold is the winner, silver the runner-up.",
    ),
    (
        "Knockout Bracket",
        "The bracket as it stands, projected forward from wherever it is confirmed.",
    ),
    (
        "Team Ratings",
        "Elo strength, FIFA rank and style tilts. Above 1.0 on attack means a team "
        "scores more than its rating implies; above 1.0 on defence means it leaks.",
    ),
    (
        "Workflow",
        "Each matchday: refresh Elo, update results and odds, regrade, rerun. The "
        "workbook regenerates from the data every time.",
    ),
]


def guide_sheet(wb: Workbook) -> None:
    sheet = wb.active
    sheet.title = "Guide"
    sheet.sheet_properties.tabColor = GOLD
    add_title(sheet, "World Cup 2026 prediction workbook: how to use it", 2)
    row = 3
    for label, text in GUIDE_ROWS:
        body_cell(sheet, row, 1, label, band=True)
        sheet.cell(row=row, column=1).font = Font(bold=True, color=NAVY)
        body_cell(sheet, row, 2, text, band=False, wrap=True)
        if label.startswith(">>"):
            for col in (1, 2):
                cell = sheet.cell(row=row, column=col)
                cell.fill = PatternFill("solid", fgColor="FDEBC8")
                cell.font = Font(bold=True, color="7A4D00")
        sheet.row_dimensions[row].height = fit_height([None, text], [18, 110], {2})
        row += 1
    set_widths(sheet, [18, 110])


NEXT_HEADERS = [
    "Date",
    "Grp",
    "Fixture",
    "Pick",
    "Result",
    "Differential (vs crowd)",
    "Scorer options (pick one): hit% [5yr goals/game]",
    "Alt scorelines (EV)",
    "Key edge",
]
NEXT_WIDTHS = [11, 5, 38, 8, 18, 22, 42, 20, 60]


def _next_match_row(fixture, pred, awaiting: bool) -> list[object]:
    """The nine cells of one Next Matches row."""
    match, mdate, home, away, group, venue, _ = fixture
    result_text = result_label(pred.score, home, away)
    if awaiting:
        result_text = f"AWAITING RESULT - {result_text}"
    tier, reason, _ = differential_flag(pred)
    return [
        mdate,
        group,
        f"{home} vs {away}  ({venue})",
        f"{pred.score[0]}-{pred.score[1]}",
        result_text,
        f"{tier}: {reason}",
        options_text(scorer_options(home, away, pred, match)),
        alts_text(pred),
        MATCH_NOTES.get(match, ""),
    ]


def next_matches_sheet(wb: Workbook, today: date) -> None:
    sheet = wb.create_sheet("Next Matches")
    sheet.sheet_properties.tabColor = GREEN
    horizon = {(today + timedelta(days=d)).isoformat() for d in range(HORIZON_DAYS)}
    headers, widths = NEXT_HEADERS, NEXT_WIDTHS
    add_title(
        sheet,
        f"Next matches ({today.isoformat()} plus {HORIZON_DAYS - 1} days), "
        "and any game still awaiting a result",
        len(headers),
    )
    sheet.append(headers)
    style_header(sheet, 2, len(headers))
    row = 3
    today_iso = today.isoformat()
    for match, mdate, home, away, group, venue, country in FIXTURES:
        if match in PLAYED:
            continue  # graded matches live in Results & Points
        # A match stays here until it is recorded, not merely until its date passes,
        # so a finished game cannot drop out of view before the result is logged.
        awaiting = mdate < today_iso
        if mdate not in horizon and not awaiting:
            continue
        pred = predict_fixture(match, home, away, country)
        fixture = (match, mdate, home, away, group, venue, country)
        values = _next_match_row(fixture, pred, awaiting)
        colour = differential_flag(pred)[2]
        for col, value in enumerate(values, start=1):
            body_cell(
                sheet,
                row,
                col,
                value,
                band=row % 2 == 1,
                wrap=col >= 6,
                center=col in (1, 2, 4),
            )
        sheet.cell(row=row, column=4).font = Font(bold=True, size=14, color=NAVY)
        draw_pick = pred.score[0] == pred.score[1]
        sheet.cell(row=row, column=5).font = Font(
            bold=True, size=12, color=AMBER if draw_pick else GREEN
        )
        sheet.cell(row=row, column=6).font = Font(bold=True, size=11, color=colour)
        sheet.row_dimensions[row].height = fit_height(values, widths, {3, 6, 7, 8, 9})
        row += 1
    set_widths(sheet, widths)
    sheet.freeze_panes = "A3"
    sheet.sheet_view.zoomScale = 110


KO_HEADERS = [
    "Date",
    "Fixture (venue)",
    "P(H/D/A)",
    "Pick",
    "Result / advance",
    "Finish (NT; Pens on a draw pick)",
    "Differential (vs crowd)",
    "Scorer options (pick one): hit% [5yr g/g]",
    "Alt scorelines (EV)",
]
KO_WIDTHS = [11, 40, 14, 8, 26, 30, 24, 44, 20]


def _knockout_row(
    match: int, home: str, away: str, pred, score: tuple[int, int]
) -> list[object]:
    """The nine cells of one KO Predictions row.

    The result and finish columns are written as prose rather than codes because
    both awards hinge on who advances, which a bare scoreline does not say.
    """
    mdate, venue = KO_SCHEDULE[match]
    is_draw = score[0] == score[1]
    favourite = home if pred.p_home >= pred.p_away else away
    result_text = (
        f"{favourite} to advance (pens) - draw after 90"
        if is_draw
        else f"{result_label(score, home, away)} - {favourite} advance"
    )
    p_nt, p_et, p_pens = resolution_probs(pred.p_draw)
    odds = f"(NT {p_nt:.0%} / ET {p_et:.0%} / Pens {p_pens:.0%})"
    finish_text = (
        f"PENALTIES - pairs with the draw pick {odds}"
        if is_draw
        else f"Normal Time  {odds}"
    )
    tier, reason, _ = differential_flag(pred, score)
    return [
        mdate,
        f"{home} vs {away}\n({venue})",
        f"{pred.p_home:.0%} / {pred.p_draw:.0%} / {pred.p_away:.0%}",
        f"{score[0]}-{score[1]}",
        result_text,
        finish_text,
        f"{tier}: {reason}",
        options_text(scorer_options(home, away, pred, match)),
        alts_text(pred),
    ]


def knockout_picks_sheet(wb: Workbook) -> None:
    """Submittable knockout picks: scoreline, who advances, scorer and finish time."""
    sheet = wb.create_sheet("KO Predictions")
    sheet.sheet_properties.tabColor = GREEN
    country = {m: c for m, _, _, c in R32}
    country.update(KO_HOST)
    bracket = confirmed_bracket()
    headers, widths = KO_HEADERS, KO_WIDTHS
    add_title(
        sheet,
        "Knockout picks: scoreline, advancing team, scorer and finish time",
        len(headers),
    )
    banner(sheet, 2, KNOCKOUT_NOTE, len(headers))
    sheet.append(headers)
    style_header(sheet, 3, len(headers))
    row = 4
    for match in sorted(bracket):
        if match in PLAYED:
            continue  # graded matches live in Results & Points
        if match not in MARKET:
            continue  # without a market anchor the pick is not submission-ready
        home, away = bracket[match]
        pred = predict_fixture(match, home, away, country[match])
        score = best_scoreline_knockout(pred.grid, pred.p_home, pred.p_away)
        is_draw = score[0] == score[1]
        values = _knockout_row(match, home, away, pred, score)
        colour = differential_flag(pred, score)[2]
        for col, value in enumerate(values, start=1):
            body_cell(
                sheet,
                row,
                col,
                value,
                band=row % 2 == 1,
                wrap=col in (2, 5, 6, 7, 8, 9),
                center=col in (1, 3, 4),
            )
        sheet.cell(row=row, column=4).font = Font(bold=True, size=14, color=NAVY)
        sheet.cell(row=row, column=5).font = Font(
            bold=True, size=11, color=AMBER if is_draw else GREEN
        )
        sheet.cell(row=row, column=7).font = Font(bold=True, size=11, color=colour)
        sheet.row_dimensions[row].height = fit_height(values, widths, {2, 5, 6, 7, 8, 9})
        row += 1
    set_widths(sheet, widths)
    sheet.freeze_panes = "A4"
    sheet.sheet_view.zoomScale = 110


def all_picks_sheet(wb: Workbook) -> None:
    sheet = wb.create_sheet("All Picks")
    headers = ["M#", "Date", "Grp", "Fixture", "Pick", "Result", "Top scorer"]
    add_title(sheet, "All 72 group matches: the picks at a glance", len(headers))
    sheet.append(headers)
    style_header(sheet, 2, len(headers))
    row = 3
    for match, mdate, home, away, group, _, country in FIXTURES:
        band = group in "ACEGIK"
        if match in PLAYED:
            hg, ag = PLAYED[match]
            values = [
                match,
                mdate,
                group,
                f"{home} vs {away}",
                f"{hg}-{ag}",
                "PLAYED (actual)",
                "",
            ]
        else:
            pred = predict_fixture(match, home, away, country)
            values = [
                match,
                mdate,
                group,
                f"{home} vs {away}",
                f"{pred.score[0]}-{pred.score[1]}",
                result_label(pred.score, home, away),
                scorer_options(home, away, pred, match)[0][0],
            ]
        for col, value in enumerate(values, start=1):
            body_cell(sheet, row, col, value, band=band, center=col in (1, 2, 3, 5))
        if match in PLAYED:
            for col in range(1, len(headers) + 1):
                cell = sheet.cell(row=row, column=col)
                cell.fill = PatternFill("solid", fgColor=PLAYED_FILL)
                cell.font = Font(italic=True, color="555555")
        else:
            sheet.cell(row=row, column=5).font = Font(bold=True, color=NAVY)
        row += 1
    set_widths(sheet, [5, 11, 5, 36, 8, 20, 34])
    sheet.freeze_panes = "A3"
    sheet.sheet_view.zoomScale = 110
    sheet.auto_filter.ref = f"A2:G{row - 1}"
