"""Refresh team Elo ratings from the eloratings.net feeds.

Teams are matched by display name rather than code, because the codes on that site
are non-standard (Scotland is SQ, for instance). The TEAMS literal in the dataset
is rewritten in place, and every change is printed so a bad feed is obvious before
it reaches a prediction.
"""

from __future__ import annotations

import os
import urllib.request
from pathlib import Path

WORLD_TSV = "https://www.eloratings.net/World.tsv"
TEAMS_TSV = "https://www.eloratings.net/en.teams.tsv"
TEAMS_FILE = Path(__file__).parent / "dataset" / "teams.py"
REQUEST_TIMEOUT = 30

ALIASES: dict[str, str] = {
    "USA": "United States",
    "Bosnia": "Bosnia and Herzegovina",
    "Curacao": "Curaçao",
}
"""Our team name -> the eloratings.net display name, where the two differ."""


def fetch(url: str) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=REQUEST_TIMEOUT) as response:
        return response.read().decode("utf-8")


def load_live_ratings() -> dict[str, int]:
    """Current Elo per team, keyed by the site's own display name."""
    code_to_name: dict[str, str] = {}
    for line in fetch(TEAMS_TSV).strip().splitlines():
        cells = line.split("\t")
        if len(cells) >= 2 and cells[0]:
            code_to_name[cells[0]] = cells[1]
    ratings: dict[str, int] = {}
    for line in fetch(WORLD_TSV).strip().splitlines():
        cells = line.split("\t")
        if len(cells) >= 4 and cells[2] in code_to_name:
            try:
                ratings[code_to_name[cells[2]]] = round(float(cells[3]))
            except ValueError:
                continue  # a non-numeric rating cell is a feed glitch, not fatal
    return ratings


def resolve(team: str, live: dict[str, int]) -> int | None:
    """Find a team's live rating by alias, exact name, then unique substring."""
    rating = live.get(ALIASES.get(team, team))
    if rating is not None:
        return rating
    candidates = [name for name in live if team.lower() in name.lower()]
    return live[candidates[0]] if len(candidates) == 1 else None


def refresh(teams_file: Path = TEAMS_FILE) -> int:
    """Rewrite the TEAMS literal with live ratings. Returns the number changed.

    The default target is the installed dataset module, which is correct for an
    editable checkout. On a read-only install that file cannot be written, so the
    caller is told to point --teams-file at a source tree rather than being handed
    a bare PermissionError from deep in the write.
    """
    from wc2026.dataset import TEAMS

    if not os.access(teams_file, os.W_OK):
        raise PermissionError(
            f"{teams_file} is not writable. The package is probably installed "
            f"read-only; pass --teams-file pointing at a source checkout."
        )

    live = load_live_ratings()
    source = teams_file.read_text()
    changed = 0
    unmatched: list[str] = []
    for team, (old_elo, fifa_rank, group) in TEAMS.items():
        new_elo = resolve(team, live)
        if new_elo is None:
            unmatched.append(team)
            continue
        if new_elo == old_elo:
            continue
        old_entry = f'"{team}": ({old_elo}, {fifa_rank}, "{group}")'
        new_entry = f'"{team}": ({new_elo}, {fifa_rank}, "{group}")'
        if old_entry in source:
            source = source.replace(old_entry, new_entry)
            print(f"  {team}: {old_elo} -> {new_elo} ({new_elo - old_elo:+d})")
            changed += 1
    teams_file.write_text(source)
    print(
        f"Elo refresh: {changed} teams updated, {len(unmatched)} unmatched {unmatched or ''}"
    )
    if changed:
        print("Now rerun: wc2026 predict && wc2026 workbook")
    return changed
