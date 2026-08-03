"""Console reports and CSV exports for predictions and grading."""

from __future__ import annotations

import csv
from pathlib import Path

from wc2026.bracket import group_table, run_knockouts
from wc2026.dataset import FIXTURES, PLAYED
from wc2026.grading import grade_all, summarise
from wc2026.predict import predict_fixture, result_label
from wc2026.scorers import scorer_options

PREDICTION_COLUMNS = [
    "match",
    "date",
    "group",
    "home",
    "away",
    "venue",
    "predicted_result",
    "predicted_score",
    "p_home",
    "p_draw",
    "p_away",
    "scorer_options_ranked",
    "top_scorelines_by_ev",
]


def prediction_rows() -> list[list[object]]:
    """One row per group fixture: the pick, its probabilities and the alternatives."""
    rows: list[list[object]] = []
    for match, date, home, away, group, venue, country in FIXTURES:
        if match in PLAYED:
            hg, ag = PLAYED[match]
            rows.append(
                [match, date, group, home, away, venue, "PLAYED", f"{hg}-{ag}"] + [""] * 5
            )
            continue
        pred = predict_fixture(match, home, away, country)
        options = scorer_options(home, away, pred, match)
        rows.append(
            [
                match,
                date,
                group,
                home,
                away,
                venue,
                result_label(pred.score, home, away),
                f"{pred.score[0]}-{pred.score[1]}",
                f"{pred.p_home:.3f}",
                f"{pred.p_draw:.3f}",
                f"{pred.p_away:.3f}",
                " | ".join(f"{n} {p:.0%}" for n, p in options),
                " | ".join(f"{h}-{a} (EV {ev:.1f})" for (h, a), ev in pred.top_scores),
            ]
        )
    return rows


def write_predictions(path: Path, rows: list[list[object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(PREDICTION_COLUMNS)
        writer.writerows(rows)


def print_predictions() -> None:
    print("GROUP-STAGE PREDICTIONS (72 matches)")
    print(
        f"{'M#':>3} {'Date':10} {'Fixture':38} {'P(H/D/A)':>17} "
        f"{'Pick':>5} {'Result':22} Scorer"
    )
    for match, date, home, away, _, _, country in FIXTURES:
        if match in PLAYED:
            hg, ag = PLAYED[match]
            print(f"{match:>3} {date:10} {home} vs {away:20} PLAYED: {hg}-{ag}")
            continue
        pred = predict_fixture(match, home, away, country)
        best = scorer_options(home, away, pred, match)[0][0]
        probs = f"{pred.p_home:.0%}/{pred.p_draw:.0%}/{pred.p_away:.0%}"
        print(
            f"{match:>3} {date:10} {home + ' vs ' + away:38} {probs:>17} "
            f"{pred.score[0]}-{pred.score[1]:>3} "
            f"{result_label(pred.score, home, away):22} {best}"
        )


def print_group_projections(tables) -> None:
    print("\nPROJECTED GROUP FINISHES (expected points)")
    for group in sorted(tables):
        ranked = ", ".join(
            f"{i + 1}.{team} {points:.1f}"
            for i, (team, points, _) in enumerate(tables[group])
        )
        print(f"  Group {group}: {ranked}")


def run_predictions(out: Path) -> None:
    """Print the full prediction report and write the CSV export."""
    print_predictions()
    tables = group_table()
    print_group_projections(tables)
    for line in run_knockouts(tables):
        print(line)
    write_predictions(out, prediction_rows())
    print(f"\nSaved: {out}")


def write_calibration(path: Path, rows: list[dict[str, object]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def run_grading(out: Path) -> None:
    """Print the graded scorecard and write the calibration CSV."""
    rows = grade_all()
    if not rows:
        print("No graded picks yet: PICKS and PLAYED must both have entries.")
        return
    write_calibration(out, rows)
    print(
        f"{'M#':>3} {'Fixture':30} {'Pick':>6} {'Actual':>6} "
        f"{'Pts':>4} {'Brier':>6} {'RPS':>6}"
    )
    for row in rows:
        print(
            f"{row['match']:>3} {row['fixture']:30} {row['pick']:>6} "
            f"{row['actual']:>6} {row['points']:>4} {row['brier']:>6} {row['rps']:>6}"
        )
    stats = summarise(rows)
    print(
        f"\nTotal points: {stats['points']} over {stats['matches']} matches "
        f"({stats['points'] / stats['matches']:.1f} per match)."
    )
    print(
        f"Breakdown: {stats['outcomes']} correct results (+10), "
        f"{stats['exact']} exact scores (+20 on top), "
        f"{stats['scorers']} scorers (+10), "
        f"{stats['resolutions']}/{stats['resolutions_graded']} knockout finishes (+10)."
    )
    print(
        f"Mean RPS: {stats['rps']:.3f} "
        f"(primary metric, ordinal; random is ~0.33, strong published models ~0.19-0.21)"
    )
    print(
        f"Mean Brier: {stats['brier']:.3f} (random is ~0.667) | "
        f"Mean log loss: {stats['logloss']:.3f} (diagnostic)"
    )
    print(f"Saved: {out}")
