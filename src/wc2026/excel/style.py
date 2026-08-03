"""Shared visual language for the workbook: palette, borders and cell helpers."""

from __future__ import annotations

from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.worksheet import Worksheet

NAVY = "1A2B4C"
GOLD = "C9A227"
SILVER = "B9C0CB"
BAND = "EAF0F8"
PLAYED_FILL = "DDDDDD"
GREEN = "2E7D32"
AMBER = "B45309"
AMBER_FILL = "FDEBC8"
AMBER_TEXT = "7A4D00"
GREY_TEXT = "888888"

THIN = Side(style="thin", color="D0D5DD")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center")

LINE_HEIGHT = 15.0
ROW_PADDING = 6


def add_title(sheet: Worksheet, text: str, n_cols: int) -> None:
    sheet.merge_cells(start_row=1, start_column=1, end_row=1, end_column=n_cols)
    cell = sheet.cell(row=1, column=1, value=text)
    cell.font = Font(bold=True, color=NAVY, size=15)
    sheet.row_dimensions[1].height = 24


def style_header(sheet: Worksheet, row: int, n_cols: int) -> None:
    for col in range(1, n_cols + 1):
        cell = sheet.cell(row=row, column=col)
        cell.font = Font(bold=True, color="FFFFFF", size=11)
        cell.fill = PatternFill("solid", fgColor=NAVY)
        cell.alignment = CENTER
        cell.border = BORDER


def set_widths(sheet: Worksheet, widths: list[int]) -> None:
    for index, width in enumerate(widths, start=1):
        sheet.column_dimensions[get_column_letter(index)].width = width


def fit_height(values: list[object], widths: list[int], wrap_cols: set[int]) -> float:
    """Row height that fits the tallest wrapped cell, so nothing is clipped."""
    max_lines = 1
    for index, value in enumerate(values, start=1):
        if value is None or index not in wrap_cols:
            continue
        chars = max(widths[index - 1] - 2, 8)
        lines = sum(max(1, -(-len(part) // chars)) for part in str(value).split("\n"))
        max_lines = max(max_lines, lines)
    return max_lines * LINE_HEIGHT + ROW_PADDING


def body_cell(
    sheet: Worksheet,
    row: int,
    col: int,
    value: object,
    *,
    band: bool,
    wrap: bool = False,
    center: bool = False,
) -> None:
    cell = sheet.cell(row=row, column=col, value=value)
    cell.border = BORDER
    if band:
        cell.fill = PatternFill("solid", fgColor=BAND)
    if wrap:
        cell.alignment = WRAP
    elif center:
        cell.alignment = CENTER


def banner(sheet: Worksheet, row: int, text: str, n_cols: int, height: int = 46) -> None:
    """A full-width amber callout used for the pick-discipline notes."""
    sheet.merge_cells(start_row=row, start_column=1, end_row=row, end_column=n_cols)
    cell = sheet.cell(row=row, column=1, value=text)
    cell.font = Font(bold=True, color=AMBER_TEXT, size=11)
    cell.fill = PatternFill("solid", fgColor=AMBER_FILL)
    cell.alignment = WRAP
    sheet.row_dimensions[row].height = height
