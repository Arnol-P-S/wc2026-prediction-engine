"""Build the multi-sheet prediction workbook.

Sheets, in reading order: Guide, Next Matches, KO Predictions, All Picks,
Results & Points, Analysis, Projected Groups, Knockout Bracket, Team Ratings.

The workbook is generated from the dataset every time, so it should never be
hand-edited. Record decisions in the dataset instead and rebuild.
"""

from __future__ import annotations

from datetime import date, datetime
from pathlib import Path

from openpyxl import Workbook

from wc2026.bracket import group_table, run_knockouts
from wc2026.excel.sheets import (
    all_picks_sheet,
    analysis_sheet,
    bracket_sheet,
    groups_sheet,
    guide_sheet,
    knockout_picks_sheet,
    next_matches_sheet,
    ratings_sheet,
    results_sheet,
)
from wc2026.excel.versioning import (
    archive_and_log,
    next_version,
    snapshot_existing,
    stamp_version,
)
from wc2026.grading import grade_all, summarise


def build_workbook(today: date | None = None) -> Workbook:
    """Assemble every sheet into a workbook, without writing it anywhere."""
    wb = Workbook()
    guide_sheet(wb)
    next_matches_sheet(wb, today or date.today())
    knockout_picks_sheet(wb)
    all_picks_sheet(wb)
    results_sheet(wb)
    analysis_sheet(wb)
    tables = group_table()
    groups_sheet(wb, tables)
    bracket_sheet(wb, run_knockouts(tables))
    ratings_sheet(wb)
    return wb


def write_workbook(out: Path, archive_dir: Path, manifest: Path) -> Path:
    """Build, version, save and archive the workbook. Returns the saved path."""
    out.parent.mkdir(parents=True, exist_ok=True)
    version = next_version(manifest)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    snapshot_existing(out, archive_dir, version)
    wb = build_workbook()
    stamp_version(wb, version, stamp)
    wb.save(out)
    points = int(summarise(grade_all()).get("points", 0))
    archive_and_log(out, archive_dir, manifest, version, stamp, points)
    print(
        f"Saved: {out} (v{version}, {len(wb.worksheets)} sheets). "
        f"Archived to {archive_dir}/, history in {manifest}"
    )
    return out


__all__ = ["build_workbook", "write_workbook"]
