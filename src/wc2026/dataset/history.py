"""Verified 2021-2025 historical priors for the WC2026 model.

Collected June 18, 2026 under a two-source
integrity rule (Wikipedia / Transfermarkt / FBref / national FAs / ESPN),
with per-datum confidence tags. Raw numbers live here; the engine never
hand-edits the derived multipliers. Full provenance + source URLs are in
research/history/team-history-5yr.md and research/history/player-scoring-5yr.md.

This module is PURE: it depends on nothing else in the project, so the tilt
module can import the derived multipliers and blend them with the qualifying-only
tilts without a circular import.

Method (mirrors the existing qualifying tilt transform so values are comparable):
- team GF/GA per game is normalized to the team's CONFEDERATION MEDIAN (median
  is robust to minnow-bashing outliers like Japan 2.97 or New Zealand 4.40),
- sqrt-damped toward 1.0 and clamped to [0.8, 1.25],
- a per-team data weight scales with verified sample size and is cut for rows
  flagged noisy (minnow-inflated / small verified subset). New Zealand (sole
  OFC, non-predictive OFC scorelines) is forced neutral.
- player scoring multipliers (centered ~1.0) come from international goals per
  game, sqrt-damped and clamped to [0.45, 1.6]; missing players default to 1.0.
"""

from __future__ import annotations

CONFED: dict[str, str] = {
    # UEFA
    "Spain": "UEFA",
    "France": "UEFA",
    "England": "UEFA",
    "Portugal": "UEFA",
    "Germany": "UEFA",
    "Netherlands": "UEFA",
    "Norway": "UEFA",
    "Croatia": "UEFA",
    "Belgium": "UEFA",
    "Switzerland": "UEFA",
    "Austria": "UEFA",
    "Turkey": "UEFA",
    "Scotland": "UEFA",
    "Sweden": "UEFA",
    "Czechia": "UEFA",
    "Bosnia": "UEFA",
    # CONMEBOL
    "Argentina": "CONMEBOL",
    "Colombia": "CONMEBOL",
    "Brazil": "CONMEBOL",
    "Ecuador": "CONMEBOL",
    "Uruguay": "CONMEBOL",
    "Paraguay": "CONMEBOL",
    # CONCACAF
    "Mexico": "CONCACAF",
    "USA": "CONCACAF",
    "Canada": "CONCACAF",
    "Panama": "CONCACAF",
    "Haiti": "CONCACAF",
    "Curacao": "CONCACAF",
    # CAF
    "Morocco": "CAF",
    "Senegal": "CAF",
    "Algeria": "CAF",
    "Ivory Coast": "CAF",
    "Egypt": "CAF",
    "Cape Verde": "CAF",
    "Tunisia": "CAF",
    "South Africa": "CAF",
    "Ghana": "CAF",
    "DR Congo": "CAF",
    # AFC
    "Japan": "AFC",
    "South Korea": "AFC",
    "Iran": "AFC",
    "Saudi Arabia": "AFC",
    "Iraq": "AFC",
    "Uzbekistan": "AFC",
    "Jordan": "AFC",
    "Qatar": "AFC",
    "Australia": "AFC",
    # OFC
    "New Zealand": "OFC",
}

# Verified 2021-2025 competitive record: team -> (matches, GF_per_game, GA_per_game,
# draw_rate, noisy). noisy=True cuts the data weight (minnow-inflated or small/subset
# sample). See research/history/team-history-5yr.md for sources and per-team caveats.
TEAM_5YR: dict[str, tuple[int, float, float, float, bool]] = {
    # UEFA
    "Spain": (55, 2.33, 0.75, 0.24, False),
    "France": (50, 2.10, 0.90, 0.28, False),
    "England": (57, 2.39, 0.56, 0.23, False),
    "Portugal": (56, 2.41, 0.82, 0.16, False),
    "Germany": (44, 2.52, 0.98, 0.23, False),
    "Netherlands": (55, 2.45, 1.05, 0.24, False),
    "Norway": (32, 2.28, 1.00, 0.19, False),
    "Croatia": (57, 1.72, 0.96, 0.28, False),
    "Belgium": (20, 2.65, 0.65, 0.35, False),
    "Switzerland": (45, 1.64, 1.29, 0.27, False),
    "Austria": (15, 1.93, 0.69, 0.13, True),  # San Marino 10-0 removed; small sample
    "Turkey": (47, 2.11, 1.45, 0.19, False),
    "Scotland": (14, 1.50, 1.43, 0.14, True),  # verified subset only
    "Sweden": (42, 1.62, 1.29, 0.14, False),
    "Czechia": (45, 1.49, 1.22, 0.24, False),
    "Bosnia": (41, 1.22, 1.63, 0.29, False),
    # CONMEBOL
    "Argentina": (52, 1.75, 0.54, 0.23, False),
    "Colombia": (49, 1.39, 0.96, 0.39, False),
    "Brazil": (34, 1.44, 0.74, 0.26, False),
    "Ecuador": (18, 0.78, 0.28, 0.44, True),  # WCQ-only, low-scoring context
    "Uruguay": (24, 1.38, 0.67, 0.37, False),
    "Paraguay": (26, 0.96, 0.92, 0.31, False),
    # CONCACAF
    "Mexico": (32, 1.34, 0.53, 0.22, False),
    "USA": (21, 1.29, 0.81, 0.29, False),
    "Canada": (
        9,
        1.11,
        0.78,
        0.33,
        True,
    ),  # Copa America block (minnow blowouts excluded)
    "Panama": (14, 1.21, 1.36, 0.21, False),
    "Haiti": (15, 1.20, 1.47, 0.20, False),
    "Curacao": (10, 2.75, 0.55, 0.30, True),  # CONCACAF minnow-inflated
    # CAF
    "Morocco": (39, 1.90, 0.54, 0.18, False),
    "Senegal": (53, 1.74, 0.58, 0.26, False),
    "Algeria": (47, 2.21, 0.81, 0.23, False),
    "Ivory Coast": (22, 1.95, 0.73, 0.27, False),
    "Egypt": (21, 1.48, 0.52, 0.20, False),
    "Cape Verde": (15, 1.60, 0.73, 0.27, False),
    "Tunisia": (16, 1.50, 0.19, 0.25, True),  # GA 0.19 vs weak opp, defense noisy
    "South Africa": (41, 1.46, 0.93, 0.32, False),
    "Ghana": (41, 1.44, 0.98, 0.34, False),
    "DR Congo": (16, 1.31, 0.69, 0.38, False),
    # AFC
    "Japan": (39, 2.97, 0.54, 0.13, False),  # attack clamp absorbs minnow inflation
    "South Korea": (36, 1.92, 0.81, 0.31, False),
    "Iran": (39, 2.13, 0.79, 0.15, False),
    "Saudi Arabia": (19, 1.05, 0.79, 0.37, False),
    "Iraq": (25, 1.68, 0.72, 0.20, False),
    "Uzbekistan": (10, 1.40, 0.70, 0.30, False),
    "Jordan": (26, 1.85, 0.77, 0.27, False),
    "Qatar": (28, 1.64, 1.43, 0.14, False),
    "Australia": (41, 1.95, 0.66, 0.22, False),
    # OFC
    "New Zealand": (
        10,
        4.40,
        0.20,
        0.00,
        True,
    ),  # forced neutral below (non-predictive)
}

# Verified key-player international goals per game (window where isolable, else career).
# Names must match the spellings in `players`; unmatched names default to a neutral 1.0
# multiplier (graceful, no effect). See research/history/player-scoring-5yr.md for sources.
INTL_GPG: dict[str, float] = {
    "Mikel Oyarzabal": 0.43,
    "Ferran Torres": 0.41,
    "Aymeric Laporte": 0.05,
    "Julian Alvarez": 0.27,
    "Lionel Messi": 0.55,
    "Cristian Romero": 0.06,
    "Lautaro Martinez": 0.46,
    "Kylian Mbappe": 0.61,
    "Ousmane Dembele": 0.14,
    "William Saliba": 0.00,
    "Harry Kane": 0.75,
    "Ollie Watkins": 0.30,
    "Dan Burn": 0.00,
    "Cristiano Ronaldo": 0.73,
    "Goncalo Ramos": 0.45,
    "Ruben Dias": 0.02,
    "Luis Diaz": 0.40,
    "James Rodriguez": 0.15,
    "Yerry Mina": 0.08,
    "Raphinha": 0.28,
    "Matheus Cunha": 0.04,
    "Gabriel Magalhaes": 0.06,
    "Vinicius Junior": 0.20,  # name standardized to match scorer pools (was "Vinicius Jr")
    "Nick Woltemade": 0.36,
    "Deniz Undav": 0.70,
    "Nico Schlotterbeck": 0.04,
    "Kai Havertz": 0.41,
    "Memphis Depay": 0.67,
    "Cody Gakpo": 0.42,
    "Virgil van Dijk": 0.17,
    "Erling Haaland": 1.16,
    "Alexander Sorloth": 0.36,
    "Andrej Kramaric": 0.31,
    "Ivan Perisic": 0.25,
    "Josko Gvardiol": 0.08,
    "Ante Budimir": 0.16,
    "Ayase Ueda": 0.47,
    "Takefusa Kubo": 0.18,
    "Ko Itakura": 0.06,
    "Enner Valencia": 0.36,
    "Kevin Rodriguez": 0.06,
    "Felix Torres": 0.10,
    "Raul Jimenez": 0.47,
    "Santiago Gimenez": 0.13,
    "Cesar Montes": 0.08,
    "Romelu Lukaku": 0.91,
    "Charles De Ketelaere": 0.16,
    "Kevin De Bruyne": 0.43,
    "Darwin Nunez": 0.34,
    "Federico Valverde": 0.12,
    "Jose Maria Gimenez": 0.00,
    "Breel Embolo": 0.40,
    "Granit Xhaka": 0.10,
    "Manuel Akanji": 0.05,
    "Marko Arnautovic": 0.49,
    "Michael Gregoritsch": 0.30,
    "Kenan Yildiz": 0.17,
    "Hakan Calhanoglu": 0.25,
    "Merih Demiral": 0.13,
    "Ayoub El Kaabi": 0.44,
    "Brahim Diaz": 0.52,
    "Ismael Saibari": 0.32,  # 10 goals / 31 caps; scored Morocco's M6+M30 (Jun 2026 verified)
    "Nayef Aguerd": 0.05,
    "Nestory Irankunda": 0.375,
    "Connor Metcalfe": 0.054,
    "Harry Souttar": 0.226,
    "Sadio Mane": 0.58,
    "Nicolas Jackson": 0.24,
    "Kalidou Koulibaly": 0.03,
    "Scott McTominay": 0.21,
    "Che Adams": 0.27,
    "Folarin Balogun": 0.39,
    "Christian Pulisic": 0.38,
    "Chris Richards": 0.08,
    "Antonio Sanabria": 0.27,
    "Miguel Almiron": 0.159,
    "Gustavo Gomez": 0.024,
    "Son Heung-min": 0.55,
    "Hwang Hee-chan": 0.27,
    "Kim Min-jae": 0.02,
    "Jonathan David": 0.55,
    "Cyle Larin": 0.48,
    "Mohamed Amoura": 0.50,
    "Riyad Mahrez": 0.44,
    "Ramy Bensebaini": 0.13,
    "Mehdi Taremi": 0.62,
    "Amirhossein Hosseinzadeh": 0.26,
    "Majid Hosseini": 0.00,
    "Viktor Gyokeres": 0.62,
    "Alexander Isak": 0.31,
    "Isak Hien": 0.00,
    "Amad Diallo": 0.35,
    "Franck Kessie": 0.22,
    "Ange-Yoan Bonny": 0.00,
    "Jose Fajardo": 0.25,
    "Cecilio Waterman": 0.27,
    "Patrik Schick": 0.54,
    "Adam Hlozek": 0.10,
    "Tomas Soucek": 0.23,
    "Mohamed Salah": 0.24,
    "Omar Marmoush": 0.21,
    "Ramy Rabia": 0.13,
    "Eldor Shomurodov": 0.51,
    "Igor Sergeev": 0.30,
    "Abdukodir Khusanov": 0.00,
    "Edin Dzeko": 0.38,
    "Jovo Lukic": 0.07,  # one-cap CB/set-piece; was defaulting to neutral 1.0 [R32 audit]
    "Ermedin Demirovic": 0.11,
    "Dailon Livramento": 0.27,
    "Ryan Mendes": 0.10,
    "Roberto Lopes": 0.00,
    "Salem Al-Dawsari": 0.25,
    "Firas Al-Buraikan": 0.20,
    "Abdulelah Al-Amri": 0.02,
    "Aymen Hussein": 0.35,
    "Ali Al-Hamadi": 0.25,
    "Hazem Mastouri": 0.23,
    "Sebastian Tounekti": 0.09,
    "Montassar Talbi": 0.06,
    "Chris Wood": 0.40,
    "Ben Waine": 0.29,
    "Duckens Nazon": 0.63,
    "Wilson Isidor": 0.40,
    "Frantzdy Pierrot": 0.65,
    "Lyle Foster": 0.31,
    "Oswin Appollis": 0.29,
    "Mothobi Mvala": 0.03,
    "Antoine Semenyo": 0.09,
    "Jordan Ayew": 0.30,
    "Thomas Partey": 0.26,
    "Ali Olwan": 0.44,
    "Mousa Al-Tamari": 0.30,
    "Yazan Al-Arab": 0.05,
    "Cedric Bakambu": 0.30,
    "Yoane Wissa": 0.25,
    "Chancel Mbemba": 0.064,
    "Akram Afif": 0.36,
    "Almoez Ali": 0.43,
    "Boualem Khoukhi": 0.06,
    "Gervane Kastaneer": 0.20,
    "Tahith Chong": 0.43,
    # EXTRA_SCORERS additions (penalty takers + goal-scoring midfielders), approximate intl
    # goals/game from pre-2026 records; tagged EST, used only for relative scorer weighting.
    "Orbelin Pineda": 0.12,
    "Luis Chavez": 0.08,
    "Teboho Mokoena": 0.10,
    "Hwang In-beom": 0.10,
    "Lee Kang-in": 0.12,
    "Lukas Provod": 0.10,
    "Stephen Eustaquio": 0.05,
    "Alphonso Davies": 0.12,
    "Lucas Paqueta": 0.15,
    "Bruno Guimaraes": 0.05,
    "Azzedine Ounahi": 0.08,
    "John McGinn": 0.18,
    "Weston McKennie": 0.12,
    "Gio Reyna": 0.10,
    "Jamal Musiala": 0.20,
    "Florian Wirtz": 0.18,
    "Tijjani Reijnders": 0.10,
    "Frenkie de Jong": 0.08,
    "Daichi Kamada": 0.18,
    "Kaoru Mitoma": 0.15,
    "Youri Tielemans": 0.12,
    "Pedri": 0.06,
    "Fabian Ruiz": 0.10,
    "Nicolas De La Cruz": 0.10,
    "Adrien Rabiot": 0.10,
    "Antoine Griezmann": 0.35,
    "Enzo Fernandez": 0.10,
    "Alexis Mac Allister": 0.12,
    "Bruno Fernandes": 0.30,
    "Bernardo Silva": 0.12,
    "Jude Bellingham": 0.25,
    "Declan Rice": 0.08,
    "Luka Modric": 0.10,
    "Mateo Kovacic": 0.06,
    "Ruben Vargas": 0.12,
    "Pape Matar Sarr": 0.08,
    "Martin Odegaard": 0.20,
    "Jhon Arias": 0.12,
    "Moises Caicedo": 0.05,
    "Alireza Jahanbakhsh": 0.15,
    "Riley McGree": 0.08,
    "Konrad Laimer": 0.06,
    "Mohamed Elneny": 0.05,
    "Ismael Bennacer": 0.05,
    "Caleb Yirenkyi": 0.10,
    # Remaining-16 verified Jun 18 (pen takers + scoring mids), approximate intl g/g, EST.
    "Kerim Alajbegovic": 0.05,
    "Esmir Bajraktarevic": 0.06,
    "Abdulaziz Hatem": 0.08,
    "Danley Jean Jacques": 0.10,
    "Diego Gomez": 0.12,
    "Julio Enciso": 0.10,
    "Juninho Bacuna": 0.30,
    "Leandro Bacuna": 0.08,
    "Mattias Svanberg": 0.10,
    "Hannibal Mejbri": 0.05,
    "Ali Abdi": 0.15,
    "Marko Stamenic": 0.075,
    "Jamiro Monteiro": 0.10,
    "Amir Al-Ammari": 0.05,
    "Gael Kakuta": 0.17,
    "Theo Bongonda": 0.10,
    "Abbosbek Fayzullaev": 0.27,
    "Adalberto Carrasquilla": 0.04,
    "Eric Davis": 0.05,
    "Luis Romo": 0.078,  # sweep Jun23
    "Julian Quinones": 0.13,  # sweep Jun23
    "Oh Hyeon-gyu": 0.25,  # sweep Jun23
    "Ladislav Krejci": 0.207,  # sweep Jun23
    "Johan Manzambi": 0.357,  # sweep Jun23
    "Dan Ndoye": 0.242,  # sweep Jun23
    "Damian Bobadilla": 0.053,  # sweep Jun23
    "Jackson Irvine": 0.171,  # sweep Jun23
    "Kerem Akturkoglu": 0.32,  # sweep Jun23
    "Arda Guler": 0.1875,  # sweep Jun23
    "Felix Nmecha": 0.2,  # sweep Jun23
    "Kendry Paez": 0.083,  # sweep Jun23
    "Keito Nakamura": 0.42,  # sweep Jun23
    "Yasin Ayari": 0.217,  # sweep Jun23
    "Anthony Elanga": 0.219,  # sweep Jun23
    "Mahmoud Trezeguet": 0.247,  # sweep Jun23
    "Mohammad Mohebi": 0.385,  # sweep Jun23
    "Eli Just": 0.239,  # sweep Jun23
    "Lamine Yamal": 0.259,  # sweep Jun23
    "Maxi Araujo": 0.167,  # sweep Jun23
    "Michael Olise": 0.389,  # sweep Jun23
    "Ismaila Sarr": 0.224,  # sweep Jun23
    "Leo Ostigard": 0.051,  # sweep Jun23
    "Amine Gouiri": 0.44,  # sweep Jun23
    "Marcel Sabitzer": 0.26,  # sweep Jun23
    "Nizar Al-Rashdan": 0.12,  # sweep Jun23
    "Daniel Munoz": 0.085,  # sweep Jun23
    "Bukayo Saka": 0.286,  # sweep Jun23
    "Joao Neves": 0.174,  # sweep Jun23
    "Petar Musa": 0.167,  # sweep Jun23
    "Martin Baturina": 0.053,  # sweep Jun23
    "Ismael Diaz": 0.304,  # sweep Jun23
    "Kevin Pina": 0.121,  # sweep Jun23
    "Omar Rekik": 0.125,  # sweep Jun23
    "Ramin Rezaeian": 0.118,  # sweep Jun23
    "Finn Surman": 0.143,  # sweep Jun23
    "Matias Galarza": 0.15,  # audit backfill Jun25 (scored M32)
}

_ATK_CLAMP = (0.80, 1.25)
_PLAYER_CLAMP = (0.45, 1.6)
_PLAYER_BASELINE_GPG = 0.30
_WEIGHT_FULL_MATCHES = 25.0
_NOISY_WEIGHT_FACTOR = 0.45


def _clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def _median(values: list[float]) -> float:
    ordered = sorted(values)
    n = len(ordered)
    if n == 0:
        return 1.0
    mid = n // 2
    if n % 2 == 1:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2.0


def _confed_medians() -> dict[str, tuple[float, float]]:
    """Median GF/g and GA/g per confederation (robust to minnow-bashing outliers)."""
    by_confed: dict[str, list[tuple[float, float]]] = {}
    for team, (_, gf, ga, _, _) in TEAM_5YR.items():
        by_confed.setdefault(CONFED[team], []).append((gf, ga))
    medians: dict[str, tuple[float, float]] = {}
    for confed, rows in by_confed.items():
        medians[confed] = (
            _median([gf for gf, _ in rows]),
            _median([ga for _, ga in rows]),
        )
    return medians


def build_team_multipliers() -> tuple[
    dict[str, float], dict[str, float], dict[str, float]
]:
    """Return (ATTACK_5YR, DEFENSE_5YR, TEAM_DATA_WEIGHT) keyed by team."""
    medians = _confed_medians()
    attack: dict[str, float] = {}
    defense: dict[str, float] = {}
    weight: dict[str, float] = {}
    for team, (matches, gf, ga, _draw, noisy) in TEAM_5YR.items():
        confed = CONFED[team]
        med_gf, med_ga = medians[confed]
        # Sole-confederation teams (OFC New Zealand) have no peers: stay neutral.
        peers = sum(1 for t in TEAM_5YR if CONFED[t] == confed)
        if peers < 2 or med_gf <= 0 or med_ga <= 0:
            attack[team] = 1.0
            defense[team] = 1.0
            weight[team] = 0.10
            continue
        attack[team] = _clamp((gf / med_gf) ** 0.5, *_ATK_CLAMP)
        defense[team] = _clamp((ga / med_ga) ** 0.5, *_ATK_CLAMP)
        w = min(1.0, matches / _WEIGHT_FULL_MATCHES)
        if noisy:
            w *= _NOISY_WEIGHT_FACTOR
        weight[team] = w
    return attack, defense, weight


def build_player_scoring() -> dict[str, float]:
    """Per-player goal-share multiplier centered ~1.0, from intl goals per game."""
    scoring: dict[str, float] = {}
    for name, gpg in INTL_GPG.items():
        scoring[name] = _clamp((gpg / _PLAYER_BASELINE_GPG) ** 0.5, *_PLAYER_CLAMP)
    return scoring


ATTACK_5YR, DEFENSE_5YR, TEAM_DATA_WEIGHT = build_team_multipliers()
PLAYER_SCORING = build_player_scoring()
