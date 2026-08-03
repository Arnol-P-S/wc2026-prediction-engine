"""The predictions that were actually submitted, match by match.

Group picks are (scoreline, scorer). Knockout picks carry two optional extras:
the finish-time call ('NT' / 'ET' / 'PENS') and, when the pick is a draw, the team
named to advance on penalties. This is the record the grader scores against, so it
is frozen: it captures what was submitted, not what the engine would say today."""

from __future__ import annotations

# The predictions actually submitted: match -> ((home_goals, away_goals), scorer)
PICKS: dict[int, tuple[tuple[int, int], str]] = {
    1: ((2, 0), "Armando Gonzalez"),
    2: ((1, 0), "Son Heung-min"),
    3: ((1, 0), "Jonathan David"),
    4: ((2, 0), "Folarin Balogun"),
    5: ((1, 2), "Breel Embolo"),
    6: ((2, 0), "Vinicius Junior"),
    7: ((0, 2), "Scott McTominay"),
    8: ((1, 2), "Kenan Yildiz"),
    9: ((4, 0), "Kai Havertz"),
    10: ((1, 0), "Memphis Depay"),
    11: ((0, 1), "Enner Valencia"),
    12: ((1, 1), "Viktor Gyokeres"),
    13: ((3, 0), "Mikel Oyarzabal"),
    14: ((1, 0), "Kevin De Bruyne"),
    15: ((0, 2), "Darwin Nunez"),
    16: ((1, 0), "Mehdi Taremi"),
    17: ((1, 0), "Kylian Mbappe"),
    18: ((0, 2), "Erling Haaland"),
    19: ((2, 0), "Julian Alvarez"),
    20: ((1, 0), "Marko Arnautovic"),
    21: ((2, 0), "Cristiano Ronaldo"),
    22: ((1, 1), "Harry Kane"),
    23: ((1, 2), "Jose Fajardo"),
    24: ((0, 2), "Luis Diaz"),
    25: ((2, 0), "Patrik Schick"),
    26: ((2, 0), "Breel Embolo"),
    27: ((2, 0), "Jonathan David"),
    28: ((1, 0), "Raul Jimenez"),
    29: ((1, 0), "Folarin Balogun"),
    30: ((0, 1), "Brahim Diaz"),
    31: ((3, 0), "Raphinha"),
    32: ((1, 1), "Kenan Yildiz"),
    33: ((2, 1), "Cody Gakpo"),
    34: ((2, 0), "Kai Havertz"),
    35: ((3, 0), "Enner Valencia"),
    36: ((0, 2), "Ayase Ueda"),
    37: ((2, 0), "Mikel Oyarzabal"),
    38: ((2, 0), "Kevin De Bruyne"),
    39: ((2, 0), "Agustin Canobbio"),
    40: ((0, 1), "Mohamed Salah"),
    41: ((1, 0), "Lionel Messi"),
    42: ((2, 0), "Kylian Mbappe"),
    43: ((1, 1), "Erling Haaland"),
    44: ((0, 1), "Mohamed Amoura"),
    45: ((2, 0), "Cristiano Ronaldo"),
    46: ((3, 0), "Harry Kane"),
    47: ((0, 2), "Ante Budimir"),
    48: ((2, 0), "Luis Diaz"),
    49: ((1, 1), "Breel Embolo"),
    50: ((2, 0), "Ermedin Demirovic"),
    51: ((0, 1), "Vinicius Junior"),
    52: ((2, 0), "Ismael Saibari"),
    53: ((0, 1), "Cesar Montes"),
    54: ((0, 1), "Son Heung-min"),
    55: ((0, 1), "Felix Nmecha"),
    57: ((2, 1), "Ayase Ueda"),
    58: ((0, 2), "Memphis Depay"),
    59: ((1, 1), "Ricardo Pepi"),
    60: ((1, 1), "Antonio Sanabria"),
    56: ((0, 2), "Amad Diallo"),
    61: ((1, 3), "Kylian Mbappe"),
    62: ((2, 0), "Sadio Mane"),
    63: ((1, 1), "Dailon Livramento"),
    64: ((0, 2), "Mikel Oyarzabal"),
    65: ((1, 0), "Mohamed Salah"),
    66: ((0, 3), "Kevin De Bruyne"),
    67: ((0, 2), "Harry Kane"),
    68: ((2, 0), "Petar Musa"),
    69: ((2, 1), "Luis Diaz"),
    70: ((0, 0), "No Goal Scorers"),
    71: ((1, 2), "Marko Arnautovic"),
    72: ((0, 3), "Lionel Messi"),
    73: ((0, 2), "Jonathan David", "NT"),  # KO pick: scoreline, scorer, finish-time
    74: ((2, 0), "Kai Havertz", "NT"),  # decisive pick -> winner Germany implied
    75: (
        (1, 1),
        "Cody Gakpo",
        "PENS",
        "Netherlands",
    ),  # draw pick -> 4th = advancing call
    76: (
        (1, 1),
        "Vinicius Junior",
        "PENS",
        "Brazil",
    ),  # draw pick -> advancing call Brazil
    77: ((2, 0), "Kylian Mbappe", "NT"),  # decisive; followed engine
    78: ((1, 2), "Erling Haaland", "NT"),  # decisive Norway; followed engine
    79: (
        (1, 0),
        "Raul Jimenez",
        "NT",
    ),  # decisive Mexico (new KO logic); followed engine
    80: ((2, 0), "Harry Kane", "NT"),  # followed engine
    81: (
        (2, 1),
        "Folarin Balogun",
        "NT",
    ),  # manual override (engine said 2-0; actual 2-0, so the exact was missed)
    82: (
        (1, 1),
        "Kevin De Bruyne",
        "PENS",
        "Belgium",
    ),  # manual override (engine said 1-0 Lukaku NT after the Jun30 update; a draw pick was submitted)
    83: ((1, 0), "Cristiano Ronaldo", "NT"),  # followed engine
    84: ((2, 0), "Mikel Oyarzabal", "NT"),  # followed engine
    85: ((2, 1), "Breel Embolo", "NT"),  # followed engine
    86: ((3, 0), "Lionel Messi", "NT"),  # followed engine
    87: ((2, 1), "Luis Diaz", "NT"),  # followed engine
    88: (
        (1, 1),
        "Nestory Irankunda",
        "PENS",
        "Egypt",
    ),  # engine line followed: the differential draw pick, landed exactly
    89: ((0, 2), "Kylian Mbappe", "NT"),  # followed engine
    90: ((0, 1), "Ismael Saibari", "NT"),  # followed engine
    91: (
        (2, 1),
        "Vinicius Junior",
        "NT",
    ),  # followed engine; Norway upset (market 50/27/23)
    92: (
        (0, 1),
        "Harry Kane",
        "NT",
    ),  # engine line followed; the Azteca differential paid
    93: ((0, 1), "Mikel Oyarzabal", "NT"),  # followed engine; 2nd KO exact (+30)
    94: (
        (1, 1),
        "Romelu Lukaku",
        "PENS",
        "Belgium",
    ),  # followed engine; declared-winner rule saved the result despite 1-4
    95: (
        (1, 0),
        "Lionel Messi",
        "NT",
    ),  # manual override: 1-0 over the engine's 2-0; Messi, result and NT all hit
    96: (
        (0, 1),
        "Luis Diaz",
        "NT",
    ),  # engine pick; Colombia lost 0-0 pens = blanked (variance)
    97: (
        (2, 0),
        "Kylian Mbappe",
        "NT",
    ),  # manual override: 2-0 over the engine's 1-0; landed exact for the full 50
    98: (
        (1, 1),
        "Mikel Oyarzabal",
        "PENS",
        "Spain",
    ),  # contrarian penalties call; Spain won in 90 (2-1), result only
    99: (
        (0, 0),
        "No Goal Scorers",
        "PENS",
        "Norway",
    ),  # contrarian Norway call; England won 2-1 in extra time, scored nothing
    100: (
        (2, 0),
        "Lionel Messi",
        "NT",
    ),  # 3-1 ET; result only (Messi blanked, first ARG game he didn't score)
    101: (
        (0, 0),
        "No Goal Scorers",
        "PENS",
        "France",
    ),  # manual override of the engine's France 1-0 Mbappe NT; Spain won 2-0, scored nothing
    102: (
        (1, 1),
        "Jude Bellingham",
        "PENS",
        "England",
    ),  # manual override; Argentina won 2-1 in normal time, scored nothing (the engine's NT call was worth 10)
    103: (
        (2, 1),
        "Kylian Mbappe",
        "NT",
    ),  # engine slate; actual 4-6 England = scorer + time only (+20)
    104: (
        (1, 1),
        "Julian Alvarez",
        "PENS",
        "Argentina",
    ),  # final submission, fully overridden (1-1, ARG on pens via E.Martinez) with
    # Alvarez over Messi (leads the line, dodges Messi pen-miss risk; Boot needs a
    # Messi BRACE now that Mbappe sits on 10, so the feed-Messi angle faded) vs
    # engine Spain 1-0 Oyarzabal NT. Max-differential coherent draw pick.
}
