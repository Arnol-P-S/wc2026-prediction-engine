"""Knockout bracket structure and confirmed pairings.

R32/R16/QF/SF/FINAL describe how the bracket feeds forward, so the engine can
project a full tournament from group-stage probabilities alone. The CONFIRMED_*
maps hold the pairings once they were actually known, and always win over a
projection. KO_SCHEDULE and KO_HOST carry dates, venues and host countries."""

from __future__ import annotations

# Round of 32 template: (match, '1X'/'2X'=group pos, '3:ABCDF'=third-place pool)
R32: list[tuple[int, str, str, str]] = [
    (73, "2A", "2B", "USA"),
    (74, "1E", "3:ABCDF", "USA"),
    (75, "1F", "2C", "MEX"),
    (76, "1C", "2F", "USA"),
    (77, "1I", "3:CDFGH", "USA"),
    (78, "2E", "2I", "USA"),
    (79, "1A", "3:CEFHI", "MEX"),
    (80, "1L", "3:EHIJK", "USA"),
    (81, "1D", "3:BEFIJ", "USA"),
    (82, "1G", "3:AEHIJ", "USA"),
    (83, "2K", "2L", "CAN"),
    (84, "1H", "2J", "USA"),
    (85, "1B", "3:EFGIJ", "CAN"),
    (86, "1J", "2H", "USA"),
    (87, "1K", "3:DEIJL", "USA"),
    (88, "2D", "2G", "USA"),
]


# Confirmed R32 bracket: group stage complete (Jun 27 2026), official FIFA third-place
# assignment. When populated, the predictor uses this instead of projecting standings.
CONFIRMED_R32: dict[int, tuple[str, str]] = {
    73: ("South Africa", "Canada"),
    74: ("Germany", "Paraguay"),
    75: ("Netherlands", "Morocco"),
    76: ("Brazil", "Japan"),
    77: ("France", "Sweden"),
    78: ("Ivory Coast", "Norway"),
    79: ("Mexico", "Ecuador"),
    80: ("England", "DR Congo"),
    81: ("USA", "Bosnia"),
    82: ("Belgium", "Senegal"),
    83: ("Portugal", "Croatia"),
    84: ("Spain", "Austria"),
    85: ("Switzerland", "Algeria"),
    86: ("Argentina", "Cape Verde"),
    87: ("Colombia", "Ghana"),
    88: ("Australia", "Egypt"),
}
# Confirmed R16 bracket: R32 complete (Jul 3 2026), all winners known.
CONFIRMED_R16: dict[int, tuple[str, str]] = {
    89: ("Paraguay", "France"),
    90: ("Canada", "Morocco"),
    91: ("Brazil", "Norway"),
    92: ("Mexico", "England"),
    93: ("Portugal", "Spain"),
    94: ("USA", "Belgium"),
    95: ("Argentina", "Egypt"),
    96: ("Switzerland", "Colombia"),
}
# Confirmed QF pairings (fill as R16 results land; M97 locked Jul 4).
CONFIRMED_QF: dict[int, tuple[str, str]] = {
    97: ("France", "Morocco"),
    98: ("Spain", "Belgium"),  # Jul 10 SoFi; Spain edged Portugal, Belgium routed USA
    99: ("Norway", "England"),  # Jul 11 Miami; Haaland brace ended Brazil
    100: ("Argentina", "Switzerland"),  # Jul 11 KC; Swiss won 0-0 pens over Colombia
}
# Confirmed SF / final pairings (fill after the QFs / SFs).
CONFIRMED_SF: dict[int, tuple[str, str]] = {
    101: ("France", "Spain"),  # Jul 14 Dallas; W97 v W98
    102: ("England", "Argentina"),  # Jul 15 Atlanta; W99 v W100
}
CONFIRMED_FINALS: dict[int, tuple[str, str]] = {
    103: ("France", "England"),  # bronze, Jul 18 Miami
    104: ("Spain", "Argentina"),  # FINAL, Jul 19 MetLife
}


# Host country per R16+ match (drives the host Elo bonus; M92 at Azteca is the big one).
KO_HOST: dict[int, str] = {
    89: "USA",
    90: "USA",
    91: "USA",
    92: "MEX",
    93: "USA",
    94: "USA",
    95: "USA",
    96: "CAN",
    97: "USA",
    98: "USA",
    99: "USA",
    100: "USA",
    101: "USA",
    102: "USA",
    103: "USA",
    104: "USA",
}


# R32 kickoff date + venue (for the workbook's upcoming-knockout view).
KO_SCHEDULE: dict[int, tuple[str, str]] = {
    73: ("2026-06-28", "SoFi Stadium, Los Angeles"),
    74: ("2026-06-29", "Gillette Stadium, Foxborough"),
    75: ("2026-06-29", "Estadio Monterrey"),
    76: ("2026-06-29", "NRG Stadium, Houston"),
    77: ("2026-06-30", "MetLife Stadium, East Rutherford"),
    78: ("2026-06-30", "AT&T Stadium, Arlington"),
    79: ("2026-06-30", "Estadio Azteca, Mexico City"),
    80: ("2026-07-01", "Mercedes-Benz Stadium, Atlanta"),
    81: ("2026-07-01", "Levi's Stadium, Santa Clara"),
    82: ("2026-07-01", "Lumen Field, Seattle"),
    83: ("2026-07-02", "BMO Field, Toronto"),
    84: ("2026-07-02", "SoFi Stadium, Los Angeles"),
    85: ("2026-07-02", "BC Place, Vancouver"),
    86: ("2026-07-03", "Hard Rock Stadium, Miami"),
    87: ("2026-07-03", "Arrowhead Stadium, Kansas City"),
    88: ("2026-07-03", "AT&T Stadium, Arlington"),
    89: ("2026-07-04", "Lincoln Financial Field, Philadelphia"),
    90: ("2026-07-04", "NRG Stadium, Houston"),
    91: ("2026-07-05", "MetLife Stadium, East Rutherford"),
    92: ("2026-07-05", "Estadio Azteca, Mexico City"),
    93: ("2026-07-06", "AT&T Stadium, Arlington"),
    94: ("2026-07-06", "Lumen Field, Seattle"),
    95: ("2026-07-07", "Mercedes-Benz Stadium, Atlanta"),
    96: ("2026-07-07", "BC Place, Vancouver"),
    97: ("2026-07-09", "Gillette Stadium, Boston"),
    98: ("2026-07-10", "SoFi Stadium, Los Angeles"),
    99: ("2026-07-11", "Hard Rock Stadium, Miami"),
    100: ("2026-07-11", "Arrowhead Stadium, Kansas City"),
    101: ("2026-07-14", "AT&T Stadium, Dallas"),
    102: ("2026-07-15", "Mercedes-Benz Stadium, Atlanta"),
    103: ("2026-07-18", "Hard Rock Stadium, Miami"),
    104: ("2026-07-19", "MetLife Stadium, East Rutherford"),
}


R16: list[tuple[int, int, int]] = [
    (89, 74, 77),
    (90, 73, 75),
    (91, 76, 78),
    (92, 79, 80),
    (93, 83, 84),
    (94, 81, 82),
    (95, 86, 88),
    (96, 85, 87),
]
QF: list[tuple[int, int, int]] = [
    (97, 89, 90),
    (98, 93, 94),
    (99, 91, 92),
    (100, 95, 96),
]
SF: list[tuple[int, int, int]] = [(101, 97, 98), (102, 99, 100)]
FINAL: tuple[int, int, int] = (104, 101, 102)
