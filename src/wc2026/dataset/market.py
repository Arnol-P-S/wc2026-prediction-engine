"""De-vigged bookmaker probabilities: the single strongest input to the model.

MARKET maps a match to (P(home), P(draw), P(away)) after the bookmaker margin has
been removed. VERIFIED_MARKET flags the lines confirmed against two independent
books, which earn a heavier blend weight. TOTALS overrides the modelled goal
expectation from over/under signals, and SCORER_MARKET holds de-vigged anytime-
goalscorer probabilities. Anytime-goalscorer cards carry a much fatter margin than
1X2 cards, so those probabilities are anchored at a lower weight.

Lines were captured across the tournament as books posted them; where a match was
re-priced, the value here is the last one recorded before kickoff."""

from __future__ import annotations

# ============================================================================
# MD3 group finals (M49-60): verified two-source sweep, Jun 24 2026.
# Fresh de-vigged lines + O/U totals + qualification/motivation reads + rotation.
# Appended as .update() so we never touch the literals above. M49 line is
# single-source (not VERIFIED). Mentality is captured objectively here:
# qualified sides REST scorers (LINEUP_OUT), draw-needers grind (Under TOTALS),
# dead rubbers are HIGH variance (see Differential column).
# ============================================================================
# ============ SEMIFINALS (researched Jul 12, fresh two-source sweep) ============
# M101 France v Spain (Jul 14 Dallas). 3 books (DK/FanDuel/bet365):
# 2.30-2.35 / 3.10-3.25 / 3.10-3.20 de-vig -> 0.41/0.29/0.30; advance France ~59%.
# O/U 2.5 near evens (DK 1.87/1.91) -> NO totals override (engine mu ~2.5 fits).
# M102 England v Argentina (Jul 15 Atlanta). 4 books (Pinnacle/
# Bovada/Unibet/DK): 2.55-2.65 / 3.00-3.15 / 2.85-3.03 de-vig -> 0.365/0.31/0.325;
# advance England ~52%. Opened ARG-fav, moved ENG-fav within hours. STRONG Under:
# Bovada main line 2.0, Pinnacle 2.25 (O 2.29 / U 1.65 at 2.5) -> TOTALS 2.2.
# ============ FINAL M104 (researched Jul 18-19, fresh sweep) ============
# Spain v Argentina, Jul 19 MetLife. DK latest 2.25/3.00/3.55
# (opened +125/+195/+275); oddschecker agg Spain 2.32/ARG 3.60; Opta 45/29/26.
# De-vig -> (0.42, 0.31, 0.27). Trophy: Spain 1.57-1.69 (~60%) / ARG 2.25-2.34.
# UNDER steamed -135 -> -155/-170 at 2.5 -> TOTALS 2.2. BTTS coin-flip slight Yes.
# Spain: opponents xG 0.31/gm (tournament low), 6 clean sheets (WC record), unchanged XI
# expected (Pedri benched again). Argentina: all 26 fit; public 65% tickets ARG/Messi.
# Messi on pens DESPITE 2 misses this WC; Oyarzabal on Spain pens (scored SF pen).
# Golden Boot: Messi 8+4 vs Mbappe 8+3 (assist tiebreak), pending Mbappe's bronze game.
# ============ BRONZE M103 (researched Jul 18 ~19:25 UTC, pre-lineup) ============
# France v England, Jul 18 Miami. DK 1.83/4.00/3.85 de-vig
# 51.7/23.7/24.6; FanDuel 1.80/4.00/4.00 -> (0.52, 0.24, 0.24) VERIFIED 2-book.
# Market prices the classic bronze GOAL-FEST: DK main total line is 3.5 (O 2.10 /
# U 1.74) -> TOTALS mu 3.4; BTTS Yes 1.41 (~69%); 16 of last 20 WC bronzes went O2.5.
# France advance 1.455 (~65%). Rotation expected BOTH sides but Mbappe STARTS (Boot
# race with Messi) and Kane/Bellingham both push to start (6 goals each). Henderson
# out; Rice/Stones/James likely rested (unconfirmed, XIs due ~20:00 UTC). No bans.
MARKET: dict[int, tuple[float, float, float]] = {
    2: (0.4, 0.29, 0.31),
    3: (0.529, 0.265, 0.206),
    4: (0.49, 0.28, 0.23),
    5: (0.1, 0.172, 0.728),
    6: (0.591, 0.232, 0.177),
    7: (0.149, 0.207, 0.644),
    8: (0.21, 0.27, 0.52),
    9: (0.93, 0.05, 0.02),
    10: (0.471, 0.251, 0.277),
    11: (0.27, 0.34, 0.39),
    12: (0.482, 0.284, 0.234),
    13: (0.9, 0.07, 0.03),
    14: (0.564, 0.248, 0.188),
    15: (0.15, 0.22, 0.63),
    16: (0.508, 0.268, 0.224),
    17: (0.648, 0.208, 0.144),
    18: (0.079, 0.151, 0.77),
    19: (0.66, 0.21, 0.13),
    20: (0.71, 0.17, 0.12),
    21: (0.74, 0.16, 0.1),
    22: (0.55, 0.25, 0.2),
    23: (0.47, 0.27, 0.26),
    24: (0.12, 0.21, 0.67),
    25: (0.49, 0.31, 0.2),
    26: (0.62, 0.24, 0.14),
    27: (0.73, 0.18, 0.09),
    28: (0.49, 0.28, 0.23),
    29: (0.601, 0.217, 0.182),  # fresh de-vig Jun 19 (USA -170/+340/+425)
    30: (0.176, 0.265, 0.558),  # fresh de-vig Jun 19 (SCO +460 / draw +272 / MAR -130)
    31: (0.868, 0.087, 0.045),  # fresh de-vig Jun 19 (BRA -1000/+1000/+2000)
    32: (0.492, 0.281, 0.227),  # fresh de-vig Jun 19 (TUR even / draw 5-2 / PAR 10-3)
    33: (0.58, 0.25, 0.17),
    34: (0.62, 0.22, 0.16),
    35: (0.8, 0.13, 0.07),
    36: (0.12, 0.24, 0.64),
    37: (0.81, 0.12, 0.07),
    38: (0.671, 0.207, 0.122),
    39: (0.66, 0.21, 0.13),
    40: (0.192, 0.247, 0.561),
    41: (0.606, 0.232, 0.162),  # de-vigged Jun 22 (Oddsshark); Under 2.5 lean
    42: (
        0.88,
        0.086,
        0.034,
    ),  # de-vigged Jun 22 (bet365 1/12); France avoid-defeat = through, Mbappe starts
    43: (
        0.43,
        0.27,
        0.3,
    ),  # de-vigged Jun 22 (FanDuel + Opta 25k sims); 2nd-place decider, draw very live
    44: (0.16, 0.23, 0.61),  # de-vigged Jun 22 (DK/ESPN); Under 2.5 favored
    45: (0.77, 0.16, 0.07),
    46: (0.74, 0.17, 0.09),
    47: (0.13, 0.23, 0.64),
    48: (0.62, 0.24, 0.14),
    49: (0.38, 0.28, 0.34),
    50: (0.675, 0.185, 0.14),
    51: (0.12, 0.19, 0.69),
    52: (0.79, 0.14, 0.07),
    53: (0.24, 0.24, 0.52),
    54: (0.17, 0.25, 0.58),
    55: (0.27, 0.27, 0.46),
    56: (0.06, 0.12, 0.82),
    57: (0.51, 0.27, 0.22),
    58: (0.04, 0.11, 0.85),
    59: (0.34, 0.25, 0.41),
    60: (0.36, 0.4, 0.24),
    61: (0.224, 0.259, 0.517),
    62: (0.673, 0.209, 0.118),
    63: (0.384, 0.182, 0.434),
    64: (0.17, 0.24, 0.59),
    65: (0.422, 0.311, 0.268),
    66: (0.125, 0.17, 0.705),
    67: (0.05, 0.12, 0.83),  # devig England 1/6, Draw 7/1, Panama 17/1 (Jun27)
    68: (0.52, 0.28, 0.2),  # Croatia -131, Ghana yet-to-concede/draw-enough (Jun27)
    69: (0.36, 0.23, 0.41),  # devig Portugal -115, Draw +235, Colombia +115 (Jun27)
    70: (0.52, 0.27, 0.21),  # DRC ~5/6 fav, UZB lost 5-0 to POR (Jun27)
    71: (
        0.24,
        0.43,
        0.33,
    ),  # devig Austria +190, Draw +131, Algeria +305; draw fav (Jun27)
    72: (0.07, 0.13, 0.8),  # Argentina -550, Draw +650, Jordan +1200 (Jun27)
    # === Round of 32 de-vigged anchors (Jun28 research; home = bracket home slot) ===
    73: (0.17, 0.27, 0.56),  # Canada fav: CAN -140, Draw +250, SA +450 [2-src]
    74: (0.7, 0.19, 0.11),  # GER -280, Draw +400, PAR +800 [2-src]
    75: (0.45, 0.29, 0.26),  # NED +105, Draw +210, MAR +260 [2-src]
    76: (0.55, 0.25, 0.2),  # BRA -135, Draw +280, JPN +390 [1-book]
    77: (0.74, 0.16, 0.1),  # FRA -330, Draw +475, SWE +900 [2-src]
    78: (0.26, 0.27, 0.47),  # Norway fav: NOR +105, Draw +250, CIV +265 [1-book]
    79: (0.45, 0.3, 0.25),  # MEX +110, Draw +220, ECU +270 host [1-book]
    80: (0.73, 0.18, 0.09),  # ENG -360/-278, Draw +440/+410, DRC +1100/+1000 [2-src]
    81: (0.66, 0.21, 0.13),  # USA -185 (Bosnia drifted +600->+800); tightened [R32 audit]
    82: (0.46, 0.3, 0.24),  # BEL +105, Draw +220, SEN +290 [thin 3-way]
    83: (
        0.54,
        0.26,
        0.2,
    ),  # PORTUGAL FIRMED: 4/5, Draw 11/4, CRO 4/1 devig (Jul2 refresh)
    84: (0.73, 0.19, 0.08),  # ESP -330, Draw +390, AUT +1100 [2-src]
    85: (
        0.51,
        0.28,
        0.21,
    ),  # bet365 -118/+240/+350 + oddschecker evens consensus (Jul2 refresh)
    86: (0.82, 0.13, 0.05),  # ARG -650, Draw +600, CPV +1900 [2-src]
    87: (
        0.57,
        0.26,
        0.17,
    ),  # two-book (FOX COL -180 / agg -135); curbs stale-Elo inflation [R32 audit]
    88: (0.29, 0.33, 0.38),  # Egypt edge: AUS +230, Draw +190, EGY +150 [2-src]
    # === Round of 16 de-vigged anchors (Jul 3-4 research) ===
    89: (0.06, 0.14, 0.8),  # FRA -500/-600 two-book [2-src]
    90: (0.2, 0.29, 0.51),  # Morocco fav: FD +370/+230/-120, b365 agrees [2-src]
    91: (0.5, 0.27, 0.23),  # BRA -110/-112/-115 three books [3-src]
    92: (0.3, 0.3, 0.4),  # ENG fav but books diverge (Azteca priced differently) [2-src]
    93: (0.23, 0.27, 0.5),  # Spain -110 DK, BetMGM -115 corroborates fav [1-book grid]
    94: (0.36, 0.29, 0.35),  # near pick'em: USA +150/+165, BEL +170 [3-src]
    95: (0.69, 0.2, 0.11),  # ARG -270/-300 [2-src]
    96: (0.3, 0.29, 0.41),  # Colombia fav +130 (b365 via SBD) [1-book, thin]
    # === Quarter-final de-vigged anchors (Jul 7-8 research, all 2+ books) ===
    97: (0.6, 0.24, 0.16),  # France -175/-180, DK+FD [2-src]
    98: (0.58, 0.24, 0.18),  # Spain -163/-160, b365+DK [2-src]
    99: (0.26, 0.26, 0.48),  # England fav (away): ENG -105/+100, NOR +280/+250 [3-src]
    100: (0.56, 0.26, 0.18),  # Argentina -140/-145, DK+FD+MGM [3-src]
    101: (0.41, 0.29, 0.3),
    102: (0.365, 0.31, 0.325),
    # ============ BRONZE M103 (researched Jul 18 ~19:25 UTC, pre-lineup) ============
    # France v England, Jul 18 Miami. DK 1.83/4.00/3.85 de-vig
    # 51.7/23.7/24.6; FanDuel 1.80/4.00/4.00 -> (0.52, 0.24, 0.24) VERIFIED 2-book.
    # Market prices the classic bronze GOAL-FEST: DK main total line is 3.5 (O 2.10 /
    # U 1.74) -> TOTALS mu 3.4; BTTS Yes 1.41 (~69%); 16 of last 20 WC bronzes went O2.5.
    # France advance 1.455 (~65%). Rotation expected BOTH sides but Mbappe STARTS (Boot
    # race with Messi) and Kane/Bellingham both push to start (6 goals each). Henderson
    # out; Rice/Stones/James likely rested (unconfirmed, XIs due ~20:00 UTC). No bans.
    103: (0.52, 0.24, 0.24),
    # ============ FINAL M104 (researched Jul 18-19, fresh sweep) ============
    # Spain v Argentina, Jul 19 MetLife. DK latest 2.25/3.00/3.55
    # (opened +125/+195/+275); oddschecker agg Spain 2.32/ARG 3.60; Opta 45/29/26.
    # De-vig -> (0.42, 0.31, 0.27). Trophy: Spain 1.57-1.69 (~60%) / ARG 2.25-2.34.
    # UNDER steamed -135 -> -155/-170 at 2.5 -> TOTALS 2.2. BTTS coin-flip slight Yes.
    # Spain: opponents xG 0.31/gm (tournament low), 6 clean sheets (WC record), unchanged XI
    # expected (Pedri benched again). Argentina: all 26 fit; public 65% tickets ARG/Messi.
    # Messi on pens DESPITE 2 misses this WC; Oyarzabal on Spain pens (scored SF pen).
    # Golden Boot: Messi 8+4 vs Mbappe 8+3 (assist tiebreak), pending Mbappe's bronze game.
    104: (0.42, 0.31, 0.27),
}


# Matches whose 1X2 line was de-vigged from two independent books. These carry the
# heavier blend weight; every other line in MARKET was single-source and carries the
# lighter one. See docs/model.md for the two weights and why they differ.
VERIFIED_MARKET: set[int] = {
    2,
    3,
    4,
    5,
    6,
    9,
    10,
    13,
    17,
    19,
    22,
    25,
    27,
    28,
    29,
    30,
    31,
    32,
    33,
    34,
    35,
    36,
    41,
    42,
    43,
    44,
    50,
    51,
    52,
    53,
    54,
    55,
    56,
    57,
    58,
    59,
    60,
    67,
    69,
    71,
    73,
    74,
    75,
    76,
    77,
    78,
    79,
    80,
    81,
    82,
    83,
    84,
    85,
    86,
    87,
    88,
    89,
    90,
    91,
    92,
    94,
    95,
    97,
    98,
    99,
    100,
    101,
    102,
    103,
    104,
}


TOTALS: dict[int, float] = {
    2: 2.2,
    5: 2.2,
    6: 2.2,
    8: 2.2,
    9: 4.6,
    11: 2.2,
    12: 2.2,
    16: 2.2,
    28: 2.1,
    30: 2.2,
    35: 3.26,
    36: 2.2,
    41: 2.3,  # ARG-AUT Under 2.5 lean (Oddsshark Under -124), cautious group decider
    44: 2.2,  # JOR-ALG Under 2.5 favored, packed Jordan defense
    49: 2.7,
    50: 2.8,
    51: 2.2,
    52: 2.9,
    53: 2.2,
    54: 2.1,
    55: 2.6,
    56: 3.1,
    57: 2.7,
    58: 2.8,
    59: 2.6,
    60: 2.2,
    63: 2.2,
    67: 2.2,  # England Under 2.5 strong (6 of 8, win to nil) [Jun27]
    68: 2.2,
    70: 2.2,  # DRC/UZB Under 2.5 -125 [Jun27]
    73: 2.2,  # SA-Canada Under 2.5 -138/-151, BTTS-No [R32]
    79: 2.2,  # Mexico-Ecuador Under 2.5 (MEX 3 clean sheets), market-confirmed [R32 audit]
    83: 2.2,  # Portugal-Croatia strong Under 2.5 -188 [R32]
    88: 2.2,  # Australia-Egypt low-scoring lean, Over 1.5 -170 [R32]
    93: 2.2,  # R16 Under 2.5 signals (DK -120/-120, -138)
    95: 2.2,  # R16 Under 2.5 signals (DK -120/-120, -138)
    96: 2.2,  # R16 Under 2.5 signals (DK -120/-120, -138)
    97: 2.3,  # M97 mild Under -120; M100 strong Under -142
    100: 2.2,  # M97 mild Under -120; M100 strong Under -142
    102: 2.2,
    103: 3.4,
    104: 2.2,
}


# === MD3 group finals M61-72: ATGS scorer-market anchors + qualification context (Jun 26) ===
# SCORER_MARKET de-vig: devigged = 0.90 / decimal_yes_odds (flat per-selection vig removal);
# blended at SCORER_MARKET_WEIGHT=0.60 in scorer_options. Two-source where available.
# === M67-72 ATGS anchors (Jun 27 slate, pulled Jun 26). Same de-vig: 0.90 / decimal_yes. ===
# M69 Colombia-Portugal OMITTED: genuine bookmaker ATGS lines were paywalled; only model-implied
# (Dimers) numbers surfaced, so we keep that match scorer-pick model-only (Ronaldo expected to start).
# M101 anytime-goalscorer card (DK via ESPN + UK books, de-vigged ~x0.85; pool names only;
# Thuram 3.80 / Mateta 3.80 have lines but are outside the France pool - Mbappe dominates).
# ATGS latest DK board de-vigged ~x0.85 (pool names only; Borja Iglesias/N.Williams
# have lines but sit outside pools - bench/rotation roles, Baena expected to start).
# ATGS provisional pre-lineup, de-vigged ~x0.85 (pool names; Thuram/Gordon/Cherki/
# Rashford have lines but sit outside pools; books diverge until XIs drop).
SCORER_MARKET: dict[int, dict[str, float]] = {
    61: {
        "Kylian Mbappe": 0.486,
        "Erling Haaland": 0.386,
        "Ousmane Dembele": 0.327,
        "Michael Olise": 0.271,
        "Alexander Sorloth": 0.207,
        "Adrien Rabiot": 0.158,
        "Martin Odegaard": 0.106,
        "Leo Ostigard": 0.06,
    },
    62: {
        "Nicolas Jackson": 0.45,
        "Sadio Mane": 0.423,
        "Ismaila Sarr": 0.383,
        "Ali Al-Hamadi": 0.15,
        "Kalidou Koulibaly": 0.113,
        "Amir Al-Ammari": 0.039,
    },
    63: {
        "Firas Al-Buraikan": 0.257,
        "Salem Al-Dawsari": 0.24,
        "Dailon Livramento": 0.225,
        "Ryan Mendes": 0.215,
        "Jamiro Monteiro": 0.138,
        "Kevin Pina": 0.129,
    },
    64: {
        "Mikel Oyarzabal": 0.405,
        "Ferran Torres": 0.356,
        "Lamine Yamal": 0.34,
        "Darwin Nunez": 0.195,
        "Fabian Ruiz": 0.157,
        "Maxi Araujo": 0.15,
        "Federico Valverde": 0.138,
        "Nicolas De La Cruz": 0.138,
        "Pedri": 0.129,
    },
    65: {"Mohamed Salah": 0.32, "Omar Marmoush": 0.25, "Mehdi Taremi": 0.208},
    66: {
        "Romelu Lukaku": 0.506,
        "Charles De Ketelaere": 0.391,
        "Kevin De Bruyne": 0.346,
        "Youri Tielemans": 0.34,
        "Chris Wood": 0.15,
    },
    67: {
        "Harry Kane": 0.573,
        "Bukayo Saka": 0.327,
        "Jude Bellingham": 0.273,
        "Jose Fajardo": 0.15,
        "Cecilio Waterman": 0.15,
    },
    68: {
        "Petar Musa": 0.29,
        "Ivan Perisic": 0.209,
        "Luka Modric": 0.209,
        "Martin Baturina": 0.188,
        "Antoine Semenyo": 0.178,
        "Jordan Ayew": 0.164,
        "Mateo Kovacic": 0.12,
        "Josko Gvardiol": 0.106,
    },
    70: {"Yoane Wissa": 0.529, "Eldor Shomurodov": 0.225, "Abbosbek Fayzullaev": 0.22},
    71: {
        "Marko Arnautovic": 0.257,
        "Michael Gregoritsch": 0.234,
        "Riyad Mahrez": 0.198,
        "Amine Gouiri": 0.205,
        "Marcel Sabitzer": 0.189,
    },
    72: {
        "Julian Alvarez": 0.497,
        "Lionel Messi": 0.273,
        "Lautaro Martinez": 0.191,
        "Ali Olwan": 0.12,
        "Mousa Al-Tamari": 0.113,
    },
    101: {
        "Kylian Mbappe": 0.38,
        "Mikel Oyarzabal": 0.29,
        "Lamine Yamal": 0.23,
        "Ousmane Dembele": 0.23,
        "Ferran Torres": 0.21,
        "Michael Olise": 0.16,
    },
    103: {
        "Kylian Mbappe": 0.5,
        "Harry Kane": 0.39,
        "Ollie Watkins": 0.29,
        "Ousmane Dembele": 0.28,
        "Jude Bellingham": 0.25,
        "Bukayo Saka": 0.24,
    },
    104: {
        "Mikel Oyarzabal": 0.33,
        "Lionel Messi": 0.33,
        "Ferran Torres": 0.25,
        "Lautaro Martinez": 0.25,
        "Lamine Yamal": 0.23,
        "Julian Alvarez": 0.23,
    },
}
