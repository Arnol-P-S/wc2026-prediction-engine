"""Team strength inputs: Elo, FIFA rank, group, and host status.

Elo is refreshed from eloratings.net by `wc2026 refresh`, which rewrites the
TEAMS literal in place. FIFA ranks are the June 11, 2026 release."""

from __future__ import annotations

# Team -> (Elo June 11-12 2026, FIFA rank, group)
TEAMS: dict[str, tuple[int, int, str]] = {
    "Mexico": (1913, 13, "A"),
    "South Africa": (1559, 61, "A"),
    "South Korea": (1723, 25, "A"),
    "Czechia": (1680, 40, "A"),
    "Canada": (1729, 30, "B"),
    "Bosnia": (1605, 64, "B"),
    "Qatar": (1411, 56, "B"),
    "Switzerland": (1928, 19, "B"),
    "Brazil": (1993, 6, "C"),
    "Morocco": (1901, 7, "C"),
    "Haiti": (1517, 83, "C"),
    "Scotland": (1745, 42, "C"),
    "USA": (1747, 17, "D"),
    "Paraguay": (1814, 41, "D"),
    "Australia": (1795, 27, "D"),
    "Turkey": (1852, 22, "D"),
    "Germany": (1908, 10, "E"),
    "Curacao": (1438, 82, "E"),
    "Ivory Coast": (1727, 33, "E"),
    "Ecuador": (1871, 23, "E"),
    "Netherlands": (1971, 8, "F"),
    "Japan": (1888, 18, "F"),
    "Sweden": (1731, 38, "F"),
    "Tunisia": (1562, 45, "F"),
    "Belgium": (1948, 9, "G"),
    "Egypt": (1742, 29, "G"),
    "Iran": (1764, 20, "G"),
    "New Zealand": (1534, 85, "G"),
    "Spain": (2232, 2, "H"),
    "Cape Verde": (1619, 67, "H"),
    "Saudi Arabia": (1596, 60, "H"),
    "Uruguay": (1841, 16, "H"),
    "France": (2121, 3, "I"),
    "Senegal": (1816, 15, "I"),
    "Iraq": (1561, 57, "I"),
    "Norway": (1951, 31, "I"),
    "Argentina": (2200, 1, "J"),
    "Algeria": (1756, 28, "J"),
    "Austria": (1821, 24, "J"),
    "Jordan": (1628, 63, "J"),
    "Portugal": (1995, 5, "K"),
    "DR Congo": (1704, 46, "K"),
    "Uzbekistan": (1631, 50, "K"),
    "Colombia": (2003, 14, "K"),
    "England": (2074, 4, "L"),
    "Croatia": (1882, 11, "L"),
    "Ghana": (1570, 73, "L"),
    "Panama": (1658, 34, "L"),
}


HOST_COUNTRY: dict[str, str] = {"Mexico": "MEX", "USA": "USA", "Canada": "CAN"}
