"""Version every generated workbook so a regeneration can never lose earlier work.

Each build stamps a version on the Guide sheet, snapshots whatever file is
currently live, archives the new one under a numbered name, and appends a row to a
manifest recording how many matches were in and what the running total was. The
manifest doubles as a performance timeline across the tournament.
"""

from __future__ import annotations

import shutil
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

from wc2026.dataset import PLAYED
from wc2026.excel.style import NAVY

KEEP_VERSIONS = 40
"""Archived workbooks to retain before the oldest are pruned."""

MANIFEST_HEADER = "version,generated_at,matches_recorded,total_points\n"
TOTAL_MATCHES = 104


def next_version(manifest: Path) -> int:
    """The next version number, read from the manifest. Starts at 1."""
    if not manifest.exists():
        return 1
    rows = [line for line in manifest.read_text().splitlines() if line[:1].isdigit()]
    return int(rows[-1].split(",")[0]) + 1 if rows else 1


def snapshot_existing(out: Path, archive_dir: Path, version: int) -> None:
    """Archive the current live file as the previous version before overwriting it.

    This catches any manual edit made to the workbook between builds, so
    regenerating can never silently destroy one.
    """
    if not out.exists():
        return
    archive_dir.mkdir(parents=True, exist_ok=True)
    dest = archive_dir / f"{out.stem}_v{max(version - 1, 0):03d}{out.suffix}"
    if not dest.exists():
        shutil.copy2(out, dest)


def archive_and_log(
    out: Path, archive_dir: Path, manifest: Path, version: int, stamp: str, points: int
) -> None:
    """Archive the freshly saved workbook and append a manifest row."""
    archive_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(out, archive_dir / f"{out.stem}_v{version:03d}{out.suffix}")
    manifest.parent.mkdir(parents=True, exist_ok=True)
    if not manifest.exists():
        manifest.write_text(MANIFEST_HEADER)
    with manifest.open("a") as handle:
        handle.write(f"{version},{stamp},{len(PLAYED)},{points}\n")
    archives = sorted(archive_dir.glob(f"{out.stem}_v*{out.suffix}"))
    for stale in archives[:-KEEP_VERSIONS]:
        stale.unlink()


def stamp_version(wb: Workbook, version: int, stamp: str) -> None:
    """Write a version line at the top of the Guide sheet, so the file is
    self-identifying: which version it is, when it was built, how much data was in."""
    guide = wb["Guide"]
    guide.insert_rows(2)
    cell = guide.cell(
        row=2,
        column=1,
        value=(
            f"Version v{version}  |  generated {stamp}  |  "
            f"{len(PLAYED)} of {TOTAL_MATCHES} matches recorded"
        ),
    )
    cell.font = Font(italic=True, size=10, color=NAVY)
