"""The reference sheets: graded results, engine internals, tables and ratings."""

from __future__ import annotations

from openpyxl import Workbook
from openpyxl.formatting.rule import DataBarRule
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from wc2026.dataset import ATTACK, DEFENSE, FIXTURES, MATCH_NOTES, PLAYED, SCORERS, TEAMS
from wc2026.excel.sheets.common import alts_text, options_text
from wc2026.excel.style import (
    BORDER,
    CENTER,
    GOLD,
    GREEN,
    NAVY,
    SILVER,
    add_title,
    body_cell,
    fit_height,
    set_widths,
    style_header,
)
from wc2026.grading import grade_match
from wc2026.predict import predict_fixture
from wc2026.scorers import scorer_options


def results_sheet(wb: Workbook) -> None:
    sheet = wb.create_sheet("Results & Points")
    headers = [
        "M#",
        "Date",
        "Fixture",
        "Engine pick",
        "Scorer pick",
        "Actual",
        "Actual scorers",
        "Points",
        "Brier",
    ]
    widths = [5, 11, 28, 9, 22, 8, 46, 8, 8]
    add_title(sheet, "Graded picks and the running total", len(headers))
    sheet.append(headers)
    style_header(sheet, 2, len(headers))
    row, total = 3, 0
    for match in sorted(PLAYED):
        graded = grade_match(match)
        if graded is None:
            continue
        total += int(graded["points"])
        values = [
            graded[key]
            for key in (
                "match",
                "date",
                "fixture",
                "pick",
                "scorer_pick",
                "actual",
                "actual_scorers",
                "points",
                "brier",
            )
        ]
        for col, value in enumerate(values, start=1):
            body_cell(
                sheet,
                row,
                col,
                value,
                band=row % 2 == 1,
                wrap=col == 7,
                center=col in (1, 2, 4, 6, 8, 9),
            )
        sheet.cell(row=row, column=8).font = Font(bold=True, size=12, color=GREEN)
        sheet.row_dimensions[row].height = fit_height(values, widths, {7})
        row += 1
    body_cell(sheet, row, 7, "TOTAL", band=True, center=True)
    body_cell(sheet, row, 8, total, band=True, center=True)
    sheet.cell(row=row, column=8).font = Font(bold=True, size=13, color=NAVY)
    sheet.cell(row=row, column=8).fill = PatternFill("solid", fgColor=GOLD)
    set_widths(sheet, widths)


def analysis_sheet(wb: Workbook) -> None:
    sheet = wb.create_sheet("Analysis")
    headers = [
        "M#",
        "Date",
        "Fixture",
        "P(Home)",
        "P(Draw)",
        "P(Away)",
        "Top scorelines (EV)",
        "Scorer options",
        "Research note",
    ]
    widths = [5, 11, 30, 8, 8, 8, 20, 40, 62]
    add_title(
        sheet,
        "Engine internals: probabilities, expected-value alternatives, research",
        len(headers),
    )
    sheet.append(headers)
    style_header(sheet, 2, len(headers))
    row = 3
    for match, mdate, home, away, group, _, country in FIXTURES:
        if match in PLAYED:
            continue
        pred = predict_fixture(match, home, away, country)
        values = [
            match,
            mdate,
            f"{home} vs {away}",
            pred.p_home,
            pred.p_draw,
            pred.p_away,
            alts_text(pred),
            options_text(scorer_options(home, away, pred, match)),
            MATCH_NOTES.get(match, ""),
        ]
        for col, value in enumerate(values, start=1):
            body_cell(
                sheet,
                row,
                col,
                value,
                band=group in "ACEGIK",
                wrap=col >= 7,
                center=col in (1, 2),
            )
            if col in (4, 5, 6):
                cell = sheet.cell(row=row, column=col)
                cell.number_format = "0%"
                cell.alignment = CENTER
        sheet.row_dimensions[row].height = fit_height(values, widths, {7, 8, 9})
        row += 1
    set_widths(sheet, widths)
    sheet.freeze_panes = "A3"
    sheet.sheet_view.zoomScale = 100
    sheet.auto_filter.ref = f"A2:I{row - 1}"


def groups_sheet(wb: Workbook, tables) -> None:
    sheet = wb.create_sheet("Projected Groups")
    add_title(sheet, "Projected group finishes (gold = winner, silver = runner-up)", 8)
    fills = [
        PatternFill("solid", fgColor=GOLD),
        PatternFill("solid", fgColor=SILVER),
        PatternFill("solid", fgColor="E8D9B5"),
        PatternFill("solid", fgColor="FFFFFF"),
    ]
    row = 3
    for index, group in enumerate(sorted(tables)):
        base = 1 + (index % 4) * 4
        if index % 4 == 0 and index > 0:
            row += 7
        head = sheet.cell(row=row, column=base, value=f"Group {group}")
        head.font = Font(bold=True, color="FFFFFF")
        head.fill = PatternFill("solid", fgColor=NAVY)
        sheet.merge_cells(
            start_row=row, start_column=base, end_row=row, end_column=base + 2
        )
        for offset, label in enumerate(["Team", "xPts", "xGD"]):
            cell = sheet.cell(row=row + 1, column=base + offset, value=label)
            cell.font = Font(bold=True, color=NAVY)
            cell.border = BORDER
        for position, (team, points, goal_diff) in enumerate(tables[group]):
            cells = [team, round(points, 1), round(goal_diff, 1)]
            for offset, value in enumerate(cells):
                cell = sheet.cell(
                    row=row + 2 + position, column=base + offset, value=value
                )
                cell.fill = fills[position]
                cell.border = BORDER
    for index in range(16):
        letter = get_column_letter(index + 1)
        sheet.column_dimensions[letter].width = 15 if index % 4 == 0 else 7


def bracket_sheet(wb: Workbook, lines: list[str]) -> None:
    sheet = wb.create_sheet("Knockout Bracket")
    add_title(sheet, "Knockout bracket, projected forward from confirmed rounds", 3)
    row = 3
    for line in lines:
        text = line.strip()
        if not text:
            continue
        cell = sheet.cell(row=row, column=1, value=text)
        if text.startswith("--") or text.startswith("KNOCKOUT BRACKET"):
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor=NAVY)
            sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        elif text.startswith("PROJECTED CHAMPION"):
            cell.font = Font(bold=True, size=14, color=NAVY)
            cell.fill = PatternFill("solid", fgColor=GOLD)
            sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=3)
        row += 1
    sheet.column_dimensions["A"].width = 80


def ratings_sheet(wb: Workbook) -> None:
    sheet = wb.create_sheet("Team Ratings")
    headers = [
        "Team",
        "Group",
        "Elo",
        "FIFA Rank",
        "Attack tilt",
        "Defense tilt",
        "Primary scorer",
    ]
    add_title(sheet, "Strength inputs: live Elo and style tilts", len(headers))
    sheet.append(headers)
    style_header(sheet, 2, len(headers))
    row = 3
    for team, (elo, fifa_rank, group) in sorted(TEAMS.items(), key=lambda kv: -kv[1][0]):
        values = [
            team,
            group,
            elo,
            fifa_rank,
            ATTACK.get(team, 1.0),
            DEFENSE.get(team, 1.0),
            SCORERS[team],
        ]
        for col, value in enumerate(values, start=1):
            body_cell(
                sheet, row, col, value, band=row % 2 == 1, center=col in (2, 3, 4, 5, 6)
            )
        row += 1
    sheet.conditional_formatting.add(
        f"C3:C{row - 1}",
        DataBarRule(
            start_type="num",
            start_value=1400,
            end_type="num",
            end_value=2200,
            color=GOLD,
            showValue=True,
        ),
    )
    set_widths(sheet, [18, 7, 9, 11, 11, 12, 26])
    sheet.freeze_panes = "A3"
