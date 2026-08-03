"""Project group tables forward and run the knockout bracket to a champion."""

from __future__ import annotations

from wc2026.dataset import (
    ACTUAL_WINNER,
    CONFIRMED_FINALS,
    CONFIRMED_QF,
    CONFIRMED_R16,
    CONFIRMED_R32,
    CONFIRMED_SF,
    FINAL,
    FIXTURES,
    KO_HOST,
    KO_SCHEDULE,
    PLAYED,
    QF,
    R16,
    R32,
    SF,
    TEAMS,
)
from wc2026.model import best_scoreline_knockout, resolution_probs
from wc2026.predict import predict_fixture
from wc2026.scorers import scorer_pick

THIRD_PLACE_MATCH = 104 - 1
DEFAULT_KO_HOST = "USA"

GroupTable = dict[str, list[tuple[str, float, float]]]


def confirmed_bracket() -> dict[int, tuple[str, str]]:
    """Every knockout pairing that was actually confirmed, newest round last."""
    return {
        **CONFIRMED_R32,
        **CONFIRMED_R16,
        **CONFIRMED_QF,
        **CONFIRMED_SF,
        **CONFIRMED_FINALS,
    }


def group_table() -> GroupTable:
    """Expected points and goal difference per team, counting played results as facts.

    Unplayed matches contribute their probability-weighted points, so a group with
    two rounds gone is part fact and part projection.
    """
    points = dict.fromkeys(TEAMS, 0.0)
    goal_diff = dict.fromkeys(TEAMS, 0.0)
    for match, _, home, away, _, _, country in FIXTURES:
        if match in PLAYED:
            hg, ag = PLAYED[match]
            points[home] += 3.0 if hg > ag else 1.0 if hg == ag else 0.0
            points[away] += 3.0 if ag > hg else 1.0 if hg == ag else 0.0
            goal_diff[home] += hg - ag
            goal_diff[away] += ag - hg
            continue
        pred = predict_fixture(match, home, away, country)
        points[home] += 3.0 * pred.p_home + pred.p_draw
        points[away] += 3.0 * pred.p_away + pred.p_draw
        goal_diff[home] += pred.lambdas[0] - pred.lambdas[1]
        goal_diff[away] += pred.lambdas[1] - pred.lambdas[0]
    tables: GroupTable = {}
    for team, (_, _, group) in TEAMS.items():
        tables.setdefault(group, []).append((team, points[team], goal_diff[team]))
    for group in tables:
        tables[group].sort(key=lambda row: (row[1], row[2]), reverse=True)
    return tables


def assign_thirds(slots: list[str], thirds: list[tuple[str, str]]) -> dict[int, str]:
    """Match qualified third-placed teams to the bracket slots that can accept them.

    Each slot admits only certain groups, so this is a constraint problem rather
    than a ranking. Backtracking finds a valid assignment; if none exists, the
    ranked order is used so a projection is always produced.
    """
    pools = [(i, set(spec.split(":")[1])) for i, spec in enumerate(slots)]

    def solve(index: int, used: set[str], result: dict[int, str]) -> bool:
        if index == len(pools):
            return True
        slot_index, allowed = pools[index]
        for group, team in thirds:
            if group in allowed and group not in used:
                result[slot_index] = team
                used.add(group)
                if solve(index + 1, used, result):
                    return True
                used.discard(group)
                del result[slot_index]
        return False

    assignment: dict[int, str] = {}
    if not solve(0, set(), assignment):
        for i, (_, team) in enumerate(thirds[: len(pools)]):
            assignment[i] = team
    return assignment


def resolve_r32(tables: GroupTable) -> list[tuple[int, str, str, str]]:
    """The round-of-32 pairings: confirmed ones if known, else projected."""
    if CONFIRMED_R32:
        return [
            (match, CONFIRMED_R32[match][0], CONFIRMED_R32[match][1], country)
            for match, _, _, country in R32
        ]
    thirds = sorted(
        ((group, rows[2][0], rows[2][1], rows[2][2]) for group, rows in tables.items()),
        key=lambda row: (row[2], row[3]),
        reverse=True,
    )[:8]
    third_slots = [spec for _, _, spec, _ in R32 if spec.startswith("3:")]
    third_map = assign_thirds(third_slots, [(g, t) for g, t, _, _ in thirds])
    matchups = []
    third_index = 0
    for match, side1, side2, country in R32:
        teams = []
        for spec in (side1, side2):
            if spec.startswith("3:"):
                teams.append(third_map.get(third_index, thirds[0][1]))
                third_index += 1
            else:
                position, group = int(spec[0]), spec[1]
                teams.append(tables[group][position - 1][0])
        matchups.append((match, teams[0], teams[1], country))
    return matchups


def actual_ko_winner(match: int, home: str, away: str) -> str | None:
    """Who advanced from a played knockout tie, or None if it has not been played."""
    if match not in PLAYED:
        return None
    home_goals, away_goals = PLAYED[match]
    if home_goals > away_goals:
        return home
    if away_goals > home_goals:
        return away
    return ACTUAL_WINNER.get(match)


def knockout_line(match: int, home: str, away: str, country: str) -> tuple[str, str]:
    """The advancing team and a one-line summary of the pick for a knockout tie.

    The finish-time call is kept coherent with the scoreline. A draw pick already
    says the tie goes past 90 minutes, so it pairs with penalties and the exact
    score and finish then land together. A decisive pick pairs with normal time,
    which is the highest-expected-value option on its own.
    """
    pred = predict_fixture(match, home, away, country)
    favourite = home if pred.p_home >= pred.p_away else away
    score = best_scoreline_knockout(pred.grid, pred.p_home, pred.p_away)
    is_draw = score[0] == score[1]
    label = f"{score[0]}-{score[1]}"
    if is_draw:
        label += f" ({favourite} win on pens)"
    scorer, _ = scorer_pick(home, away, pred, match)
    p_nt, p_et, p_pens = resolution_probs(pred.p_draw)
    finish = "PENS" if is_draw else "NT"
    summary = (
        f"M{match}: {home} vs {away} -> {label}, scorer: {scorer}, "
        f"finish: {finish} (NT {p_nt:.0%}/ET {p_et:.0%}/Pens {p_pens:.0%})"
    )
    return favourite, summary


def _played_line(match: int, home: str, away: str, winner: str) -> str:
    hg, ag = PLAYED[match]
    return f"  M{match}: {home} vs {away} -> PLAYED {hg}-{ag}, {winner} advanced"


def run_knockouts(tables: GroupTable) -> list[str]:
    """Walk the bracket from the round of 32 to the final, round by round.

    Played ties resolve to their real winner and confirmed pairings always beat a
    projection, so as the tournament progresses the projection shrinks to only the
    ties that have not happened yet.
    """
    lines = ["", "KNOCKOUT BRACKET (projected where not yet played)"]
    winners: dict[int, str] = {}
    for match, home, away, country in resolve_r32(tables):
        won = actual_ko_winner(match, home, away)
        if won:
            winners[match] = won
            lines.append(_played_line(match, home, away, won))
            continue
        winners[match], summary = knockout_line(match, home, away, country)
        lines.append("  " + summary)

    confirmed = confirmed_bracket()
    for label, rounds in (
        ("ROUND OF 16", R16),
        ("QUARTERFINALS", QF),
        ("SEMIFINALS", SF),
    ):
        lines.append(f"  -- {label} --")
        for match, feed1, feed2 in rounds:
            home, away = confirmed.get(match, (winners[feed1], winners[feed2]))
            won = actual_ko_winner(match, home, away)
            if won:
                winners[match] = won
                lines.append(_played_line(match, home, away, won))
                continue
            winners[match], summary = knockout_line(
                match, home, away, KO_HOST.get(match, DEFAULT_KO_HOST)
            )
            lines.append("  " + summary)

    # The third-place match is scored like any other knockout tie, so it is
    # projected rather than discovered late. Its teams are the two losing
    # semi-finalists.
    losers = []
    for sf_match, feed_a, feed_b in SF:
        pair = (winners[feed_a], winners[feed_b])
        losers.append(pair[1] if winners[sf_match] == pair[0] else pair[0])
    winners[THIRD_PLACE_MATCH], summary = knockout_line(
        THIRD_PLACE_MATCH, losers[0], losers[1], DEFAULT_KO_HOST
    )
    third_date, third_venue = KO_SCHEDULE[THIRD_PLACE_MATCH]
    lines.append(f"  -- THIRD PLACE ({third_date}, {third_venue}) --")
    lines.append("  " + summary)

    final_match, feed1, feed2 = FINAL
    winners[final_match], summary = knockout_line(
        final_match, winners[feed1], winners[feed2], DEFAULT_KO_HOST
    )
    final_date, final_venue = KO_SCHEDULE[final_match]
    lines.append(f"  -- FINAL ({final_date}, {final_venue}) --")
    lines.append("  " + summary)
    lines.append(f"  PROJECTED CHAMPION: {winners[final_match]}")
    return lines
