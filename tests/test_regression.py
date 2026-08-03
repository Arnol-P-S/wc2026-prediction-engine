"""End-to-end regression tests that pin the published season numbers in place.

Every expected value here was read out of the current engine and hard-coded. These
tests do not check that the model is *right*, they check that it has not silently
changed: the tournament is over, the scorecard is published, and any drift in the
dataset, the maths or the reporting layer has to be a deliberate decision rather
than something discovered months later.
"""

from __future__ import annotations

from datetime import date
from pathlib import Path

import pytest

from wc2026.cli import build_parser
from wc2026.dataset import FIXTURES
from wc2026.excel import build_workbook
from wc2026.grading import grade_all, summarise
from wc2026.predict import predict_fixture
from wc2026.report import (
    PREDICTION_COLUMNS,
    prediction_rows,
    write_calibration,
    write_predictions,
)

RESULTS_DIR = Path(__file__).resolve().parents[1] / "results"

PROB_TOLERANCE = 1e-4
"""Four decimal places. Tight enough to catch a changed constant or blend weight,
loose enough to survive platform floating-point noise."""

FIXTURE_BY_MATCH = {row[0]: row for row in FIXTURES}

# (match, home, away, venue country, p_home, p_draw, p_away, submitted scoreline)
FixtureCase = tuple[int, str, str, str, float, float, float, tuple[int, int]]

FIXTURE_CASES: list[FixtureCase] = [
    # Host bonus and no bookmaker line at all: the pure Elo plus style-tilt path.
    (1, "Mexico", "South Africa", "MEX", 0.920860, 0.074051, 0.005089, (3, 0)),
    # Heavy favourite with a verified line and an Over-4.5 totals override.
    (9, "Germany", "Curacao", "USA", 0.919950, 0.064323, 0.015727, (4, 0)),
    # Verified line, clear favourite, no totals override: the common case.
    (22, "England", "Croatia", "USA", 0.558617, 0.296936, 0.144447, (2, 0)),
    # Single-source line only, so the lighter early-market weight applies. This is
    # the match the old incoherent bucket rescale used to flip outright.
    (23, "Ghana", "Panama", "CAN", 0.287825, 0.333712, 0.378463, (1, 1)),
    # Three-way coin flip with a verified line and an Under totals override.
    (59, "Turkey", "USA", "USA", 0.310438, 0.335983, 0.353580, (1, 1)),
    # Draw-heavy low total: the case draw inflation is meant to handle.
    (60, "Paraguay", "Australia", "USA", 0.284792, 0.459195, 0.256013, (1, 1)),
]

EXPECTED_SHEETS = [
    "Guide",
    "Next Matches",
    "KO Predictions",
    "All Picks",
    "Results & Points",
    "Analysis",
    "Projected Groups",
    "Knockout Bracket",
    "Team Ratings",
]

WORKBOOK_DATE = date(2026, 8, 3)
"""Fixed so the Next Matches sheet cannot make the build depend on the wall clock."""


@pytest.fixture(scope="module")
def season() -> dict[str, float]:
    return summarise(grade_all())


@pytest.mark.parametrize(
    ("key", "expected"),
    [
        ("matches", 104),
        ("points", 1490),
        ("outcomes", 65),
        ("exact", 10),
        ("scorers", 44),
        ("resolutions", 20),
        ("resolutions_graded", 32),
    ],
)
def test_season_scorecard_totals(
    season: dict[str, float], key: str, expected: int
) -> None:
    assert season[key] == expected


@pytest.mark.parametrize(
    ("key", "expected"),
    [("rps", 0.140), ("brier", 0.458), ("logloss", 0.777)],
)
def test_season_calibration_metrics(
    season: dict[str, float], key: str, expected: float
) -> None:
    # Published to three decimals, so that is the resolution the claim is made at.
    assert round(season[key], 3) == expected


def test_every_graded_row_is_scored_consistently(season: dict[str, float]) -> None:
    # Points are fully determined by the four hit flags, so the headline total has
    # to reconcile with the breakdown or one of the two is wrong.
    expected = (
        10 * season["outcomes"]
        + 20 * season["exact"]
        + 10 * season["scorers"]
        + 10 * season["resolutions"]
    )
    assert season["points"] == expected


@pytest.mark.parametrize(
    ("match", "home", "away", "country", "p_home", "p_draw", "p_away", "score"),
    FIXTURE_CASES,
    ids=[f"m{case[0]}" for case in FIXTURE_CASES],
)
def test_fixture_prediction_is_stable(
    match: int,
    home: str,
    away: str,
    country: str,
    p_home: float,
    p_draw: float,
    p_away: float,
    score: tuple[int, int],
) -> None:
    # Guard the inputs first: a reordered or edited FIXTURES row would otherwise
    # make the probability assertions below silently test a different match.
    _, _, actual_home, actual_away, _, _, actual_country = FIXTURE_BY_MATCH[match]
    assert (actual_home, actual_away, actual_country) == (home, away, country)

    pred = predict_fixture(match, home, away, country)
    assert pred.p_home == pytest.approx(p_home, abs=PROB_TOLERANCE)
    assert pred.p_draw == pytest.approx(p_draw, abs=PROB_TOLERANCE)
    assert pred.p_away == pytest.approx(p_away, abs=PROB_TOLERANCE)
    assert pred.score == score
    assert pred.p_home + pred.p_draw + pred.p_away == pytest.approx(1.0)


def test_prediction_rows_cover_every_group_fixture() -> None:
    rows = prediction_rows()
    assert len(rows) == 72
    assert [row[0] for row in rows] == [fixture[0] for fixture in FIXTURES]


def test_prediction_rows_are_rectangular() -> None:
    # Every row must fill the documented header, including the played rows that
    # pad the prediction columns with blanks.
    assert len(PREDICTION_COLUMNS) == 13
    assert {len(row) for row in prediction_rows()} == {13}


def test_predictions_csv_matches_the_committed_export(tmp_path: Path) -> None:
    out = tmp_path / "predictions.csv"
    write_predictions(out, prediction_rows())
    assert out.read_bytes() == (RESULTS_DIR / "predictions.csv").read_bytes()


def test_calibration_csv_matches_the_committed_export(tmp_path: Path) -> None:
    out = tmp_path / "calibration.csv"
    write_calibration(out, grade_all())
    assert out.read_bytes() == (RESULTS_DIR / "calibration.csv").read_bytes()


def test_workbook_has_the_expected_sheets_in_reading_order() -> None:
    # Built in memory only: writing it would version and archive into the repo.
    workbook = build_workbook(WORKBOOK_DATE)
    assert workbook.sheetnames == EXPECTED_SHEETS


@pytest.mark.parametrize("command", ["predict", "grade", "workbook", "refresh"])
def test_cli_exposes_subcommand(command: str) -> None:
    # Parsing with no extra arguments also proves each subcommand is usable bare.
    assert build_parser().parse_args([command]).command == command


def test_cli_requires_a_subcommand() -> None:
    with pytest.raises(SystemExit):
        build_parser().parse_args([])
