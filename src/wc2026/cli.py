"""Command line entry point: `wc2026 <command>`."""

from __future__ import annotations

import argparse
from pathlib import Path

OUTPUT_DIR = Path("output")
PREDICTIONS_CSV = OUTPUT_DIR / "predictions.csv"
CALIBRATION_CSV = OUTPUT_DIR / "calibration.csv"
WORKBOOK = OUTPUT_DIR / "wc2026_predictions.xlsx"
ARCHIVE_DIR = OUTPUT_DIR / "versions"
MANIFEST = OUTPUT_DIR / "workbook-versions.csv"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="wc2026",
        description=(
            "World Cup 2026 prediction engine: Elo and Dixon-Coles Poisson blended "
            "with de-vigged bookmaker odds."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    predict = sub.add_parser(
        "predict", help="print predictions and the projected bracket, write a CSV"
    )
    predict.add_argument("-o", "--out", type=Path, default=PREDICTIONS_CSV)

    grade = sub.add_parser(
        "grade", help="score submitted picks against results, write calibration data"
    )
    grade.add_argument("-o", "--out", type=Path, default=CALIBRATION_CSV)

    workbook = sub.add_parser("workbook", help="build the styled Excel workbook")
    workbook.add_argument("-o", "--out", type=Path, default=WORKBOOK)
    workbook.add_argument("--archive-dir", type=Path, default=ARCHIVE_DIR)
    workbook.add_argument("--manifest", type=Path, default=MANIFEST)

    refresh = sub.add_parser("refresh", help="pull live Elo ratings into the dataset")
    refresh.add_argument(
        "--teams-file",
        type=Path,
        default=None,
        help=(
            "dataset/teams.py to rewrite. Defaults to the installed one, which is "
            "what you want for an editable checkout. Point this at your source tree "
            "if the package is installed read-only."
        ),
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    # Imported lazily so `--help` stays fast and `refresh` does not pay for openpyxl.
    if args.command == "predict":
        from wc2026.report import run_predictions

        run_predictions(args.out)
    elif args.command == "grade":
        from wc2026.report import run_grading

        run_grading(args.out)
    elif args.command == "workbook":
        from wc2026.excel import write_workbook

        write_workbook(args.out, args.archive_dir, args.manifest)
    elif args.command == "refresh":
        from wc2026.elo import TEAMS_FILE, refresh

        refresh(args.teams_file or TEAMS_FILE)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
