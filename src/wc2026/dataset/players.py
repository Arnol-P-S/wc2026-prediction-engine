"""Per-team goal-scorer pools.

SCORERS is the talisman, SCORER_BACKUP the second option, SET_PIECE_THREAT the
aerial or dead-ball threat (centre-backs and target men score a large share of
tournament goals), and EXTRA_SCORERS the penalty taker plus a scoring midfielder.
`scorer_options` draws candidates from all four in that priority order."""

from __future__ import annotations

# Team -> primary goal-scorer pick (verified in final squads, June 2026)
SCORERS: dict[str, str] = {
    "Mexico": "Raul Jimenez",
    "South Africa": "Lyle Foster",
    "South Korea": "Son Heung-min",
    "Czechia": "Patrik Schick",
    "Canada": "Jonathan David",
    "Bosnia": "Edin Dzeko",
    "Qatar": "Akram Afif",
    "Switzerland": "Breel Embolo",
    "Brazil": "Vinicius Junior",  # tournament top scorer (3 in 3); Cunha (backup) preseason No9 but Vini is the threat [R32 fix]
    "Morocco": "Ayoub El Kaabi",
    "Haiti": "Duckens Nazon",
    "Scotland": "Scott McTominay",
    "USA": "Folarin Balogun",
    "Paraguay": "Antonio Sanabria",
    "Australia": "Nestory Irankunda",  # promoted from backup: scored in M8 (verified). Was "Mohamed Toure" (unverified club/role, audit Jun 18)
    "Turkey": "Kenan Yildiz",
    "Germany": "Kai Havertz",  # lone striker, 3 group goals (Woltemade depth CF, no goals) [sweep Jun23]
    "Curacao": "Gervane Kastaneer",
    "Ivory Coast": "Amad Diallo",  # promoted: Bonny debuted Jun 2026 (2 caps, 0 goals); Diallo proven, scored M11 (audit Jun 18)
    "Ecuador": "Enner Valencia",
    "Netherlands": "Memphis Depay",
    "Japan": "Ayase Ueda",
    "Sweden": "Viktor Gyokeres",
    "Tunisia": "Hazem Mastouri",
    "Belgium": "Romelu Lukaku",
    "Egypt": "Mohamed Salah",
    "Iran": "Mehdi Taremi",
    "New Zealand": "Chris Wood",
    "Spain": "Mikel Oyarzabal",
    "Cape Verde": "Dailon Livramento",
    "Saudi Arabia": "Salem Al-Dawsari",
    "Uruguay": "Darwin Nunez",
    "France": "Kylian Mbappe",
    "Senegal": "Sadio Mane",
    "Iraq": "Aymen Hussein",
    "Norway": "Erling Haaland",
    "Argentina": "Julian Alvarez",
    "Algeria": "Mohamed Amoura",
    "Austria": "Marko Arnautovic",
    "Jordan": "Ali Olwan",
    "Portugal": "Cristiano Ronaldo",
    "DR Congo": "Yoane Wissa",  # dangerman, scored M21 (Bakambu demoted) [sweep Jun23]
    "Uzbekistan": "Eldor Shomurodov",
    "Colombia": "Luis Diaz",
    "England": "Harry Kane",
    "Croatia": "Petar Musa",  # Dalic starts Musa, scored M22 (Kramaric rotated) [sweep Jun23]
    "Ghana": "Antoine Semenyo",
    "Panama": "Jose Fajardo",
}

# Scorer picks flagged with fitness/role risk -> safer alternative
SCORER_ALTS: dict[str, str] = {
    "Belgium": "Charles De Ketelaere (Lukaku barely played in 2025-26)",
    "Uruguay": "Federico Valverde (Nunez no club football since Feb)",
    "Jordan": "Ali Olwan now fit (scored MD1 vs Austria); Al-Tamari secondary",
    "Brazil": "Matheus Cunha (No 9 role unsettled; Raphinha is talisman)",
    "Sweden": "Alexander Isak (Gyokeres primary, Isak fitness doubt)",
}


# Second scorer option per team (penalty takers / in-form depth, from squad research)
SCORER_BACKUP: dict[str, str] = {
    "Mexico": "Santiago Gimenez",
    "South Africa": "Oswin Appollis",
    "South Korea": "Hwang Hee-chan",
    "Czechia": "Adam Hlozek",
    "Canada": "Cyle Larin",
    "Bosnia": "Ermedin Demirovic",
    "Qatar": "Almoez Ali",
    "Switzerland": "Granit Xhaka",
    "Brazil": "Matheus Cunha",
    "Morocco": "Brahim Diaz",
    "Haiti": "Wilson Isidor",
    "Scotland": "Che Adams",
    "USA": "Christian Pulisic",
    "Paraguay": "Miguel Almiron",
    "Australia": "Connor Metcalfe",  # also scored M8 (verified); replaces Irankunda now promoted to primary
    "Turkey": "Hakan Calhanoglu",
    "Germany": "Deniz Undav",
    "Curacao": "Tahith Chong",
    "Ivory Coast": "Ange-Yoan Bonny",  # demoted to backup (unproven); Diallo now primary
    "Ecuador": "Kevin Rodriguez",
    "Netherlands": "Cody Gakpo",
    "Japan": "Takefusa Kubo",
    "Sweden": "Alexander Isak",
    "Tunisia": "Sebastian Tounekti",
    "Belgium": "Charles De Ketelaere",
    "Egypt": "Omar Marmoush",
    "Iran": "Amirhossein Hosseinzadeh",
    "New Zealand": "Ben Waine",
    "Spain": "Ferran Torres",
    "Cape Verde": "Ryan Mendes",
    "Saudi Arabia": "Firas Al-Buraikan",
    "Uruguay": "Federico Valverde",
    "France": "Ousmane Dembele",
    "Senegal": "Nicolas Jackson",
    "Iraq": "Ali Al-Hamadi",
    "Norway": "Alexander Sorloth",
    "Argentina": "Lionel Messi",
    "Algeria": "Riyad Mahrez",
    "Austria": "Michael Gregoritsch",
    "Jordan": "Mousa Al-Tamari",
    "Portugal": "Goncalo Ramos",
    "DR Congo": "Fiston Mayele",  # was dup of SCORERS (Wissa); Mayele scored M70 [R32 audit]
    "Uzbekistan": "Igor Sergeev",
    "Colombia": "James Rodriguez",
    "England": "Ollie Watkins",
    "Croatia": "Ivan Perisic",
    "Ghana": "Jordan Ayew",
    "Panama": "Cecilio Waterman",
}


# Primary set-piece / aerial GOAL threat per team (often a CB or target man), from
# two-source research, June 2026. This tournament's goals skew heavily to set pieces scored
# by defenders/midfielders, so scorer_options surfaces these alongside the strikers.
SET_PIECE_THREAT: dict[str, str] = {
    "Mexico": "Cesar Montes",
    "South Africa": "Mothobi Mvala",
    "South Korea": "Kim Min-jae",
    "Czechia": "Ladislav Krejci",  # CB pen/set-piece taker, scored M2
    "Canada": "Cyle Larin",
    "Bosnia": "Jovo Lukic",
    "Qatar": "Boualem Khoukhi",
    "Switzerland": "Manuel Akanji",
    "Brazil": "Gabriel Magalhaes",
    "Morocco": "Nayef Aguerd",
    "Haiti": "Frantzdy Pierrot",
    "Scotland": "Scott McTominay",
    "USA": "Chris Richards",
    "Paraguay": "Gustavo Gomez",
    "Australia": "Harry Souttar",
    "Turkey": "Merih Demiral",
    "Germany": "Nico Schlotterbeck",
    "Curacao": "Tahith Chong",  # Janga OMITTED from final 26-man squad (2-sourced, audit Jun 18); not at tournament
    "Ivory Coast": "Franck Kessie",
    "Ecuador": "Felix Torres",
    "Netherlands": "Virgil van Dijk",
    "Japan": "Ko Itakura",
    "Sweden": "Isak Hien",
    "Tunisia": "Omar Rekik",  # CB, scored Tunisia's only WC goal
    "Belgium": "Romelu Lukaku",
    "Egypt": "Ramy Rabia",
    "Iran": "Ramin Rezaeian",  # set-piece RB, scored M16
    "New Zealand": "Finn Surman",  # CB, scored M40
    "Spain": "Aymeric Laporte",
    "Cape Verde": "Kevin Pina",  # scored M39 from set play
    "Saudi Arabia": "Abdulelah Al-Amri",
    "Uruguay": "Jose Maria Gimenez",
    "France": "William Saliba",
    "Senegal": "Kalidou Koulibaly",
    "Iraq": "Aymen Hussein",
    "Norway": "Leo Ostigard",  # CB, scored M18
    "Argentina": "Cristian Romero",
    "Algeria": "Ramy Bensebaini",
    "Austria": "Michael Gregoritsch",
    "Jordan": "Yazan Al-Arab",
    "Portugal": "Ruben Dias",
    "DR Congo": "Chancel Mbemba",
    "Uzbekistan": "Abdukodir Khusanov",
    "Colombia": "Yerry Mina",
    "England": "Dan Burn",
    "Croatia": "Josko Gvardiol",
    "Ghana": "Thomas Partey",
    "Panama": "Cecilio Waterman",
}


# Extra scorer candidates: each team's PENALTY TAKER and goal-scoring MIDFIELDER, where
# distinct from the striker/set-piece/backup already listed. Added Jun 18 after M25 (both
# Czechia-SA scorers were midfielders, incl. SA pen-taker Mokoena, none on the old 4-name
# shortlist). scorer_options appends these so penalty/midfield scorers can surface. Only
# confident, squad-likely names; teams omitted just keep the 4-name shortlist (graceful).
EXTRA_SCORERS: dict[str, list[str]] = {
    "Mexico": [
        "Orbelin Pineda",
        "Luis Chavez",
        "Luis Romo",
        "Julian Quinones",
    ],  # Romo scored M28; Quinones M1
    "South Africa": ["Teboho Mokoena"],  # pen taker + mid; scored M25
    "South Korea": [
        "Hwang In-beom",
        "Lee Kang-in",
        "Oh Hyeon-gyu",
    ],  # Hwang scored M2; Oh M2 winner
    "Czechia": ["Lukas Provod"],
    "Canada": ["Stephen Eustaquio", "Alphonso Davies"],
    "Brazil": [
        "Lucas Paqueta",
        "Bruno Guimaraes",
    ],  # Vini Jr promoted to SCORERS lead (was missing from KO pool)
    "Morocco": [
        "Ismael Saibari",
        "Azzedine Ounahi",
        "Achraf Hakimi",
    ],  # Saibari top scorer (3); Hakimi scored M52 [R32 audit]
    "Scotland": ["John McGinn"],  # scored M7
    "USA": ["Weston McKennie", "Gio Reyna"],
    "Germany": [
        "Jamal Musiala",
        "Florian Wirtz",
        "Felix Nmecha",
    ],  # Musiala+Nmecha scored M9
    "Netherlands": [
        "Tijjani Reijnders",
        "Frenkie de Jong",
        "Brian Brobbey",
        "Crysencio Summerville",
    ],  # Brobbey+Summerville scored 2 each [R32 audit]
    "Japan": [
        "Daichi Kamada",
        "Kaoru Mitoma",
        "Keito Nakamura",
        "Daizen Maeda",
        "Junya Ito",
    ],  # Kamada+Nakamura scored M10; Maeda M57, Ito M36 [R32 audit]
    "Belgium": [
        "Kevin De Bruyne",
        "Youri Tielemans",
        "Leandro Trossard",
    ],  # Trossard brace M66 [R32 audit]
    "Spain": ["Pedri", "Fabian Ruiz", "Lamine Yamal"],  # Yamal scored M37
    "Uruguay": ["Nicolas De La Cruz", "Maxi Araujo"],  # Araujo scored M15, M39
    "France": [
        "Adrien Rabiot",
        "Antoine Griezmann",
        "Michael Olise",
    ],  # Olise winger 0.39 g/g
    "Argentina": ["Lautaro Martinez", "Enzo Fernandez", "Alexis Mac Allister"],
    "Portugal": [
        "Bruno Fernandes",
        "Bernardo Silva",
        "Joao Neves",
        "Rafael Leao",
    ],  # Bruno pens; Neves scored M21; Leao starting winger, scored M45 [R32 audit]
    "England": [
        "Jude Bellingham",
        "Declan Rice",
        "Bukayo Saka",
    ],  # Bellingham scored M22; Saka winger
    "Croatia": [
        "Luka Modric",
        "Mateo Kovacic",
        "Martin Baturina",
        "Ante Budimir",
    ],  # Baturina scored M22; Budimir rotation No9
    "Switzerland": [
        "Ruben Vargas",
        "Johan Manzambi",
        "Dan Ndoye",
    ],  # Manzambi brace M26
    "Senegal": [
        "Pape Matar Sarr",
        "Ismaila Sarr",
        "Iliman Ndiaye",
        "Idrissa Gana Gueye",
    ],  # I.Sarr M43; Gueye brace M62, Ndiaye scored M62 [R32 audit]
    "Norway": ["Martin Odegaard"],
    "Colombia": ["Jhon Arias", "Daniel Munoz"],  # Munoz scored M24
    "Ecuador": [
        "Moises Caicedo",
        "Kendry Paez",
        "Gonzalo Plata",
        "Nilson Angulo",
    ],  # Paez pen taker; Plata+Angulo scored M55 (only Ecuador scorers) [R32 audit]
    "Iran": ["Alireza Jahanbakhsh", "Mohammad Mohebi"],  # Mohebi scored M16
    "Australia": ["Riley McGree", "Jackson Irvine"],  # Irvine scoring mid
    "Austria": ["Konrad Laimer", "Marcel Sabitzer"],  # Sabitzer scoring mid
    "Egypt": ["Mohamed Elneny", "Mahmoud Trezeguet"],  # Trezeguet scored M40
    "Ivory Coast": [
        "Franck Kessie",
        "Nicolas Pepe",
    ],  # Kessie pen/set-piece; Pepe brace M56 [R32 audit]
    "Algeria": [
        "Ismael Bennacer",
        "Amine Gouiri",
    ],  # Gouiri started+scored M44 (0.44 g/g)
    "Ghana": [
        "Caleb Yirenkyi",
        "Inaki Williams",
    ],  # Yirenkyi scored M23; Inaki Williams co-lead, Kudus OUT [R32 audit]
    # Remaining teams verified Jun 18 (pen taker + scoring midfielder). Turkey, Saudi Arabia,
    # and Jordan omitted: their taker is the listed striker and they have no distinct scoring
    # central midfielder (Calhanoglu/Al-Tamari already sit in the backup slot), not fabricated.
    "Bosnia": [
        "Kerim Alajbegovic",
        "Esmir Bajraktarevic",
        "Ermin Mahmic",
    ],  # Mahmic joint-top (2) [R32 audit]
    "Qatar": ["Abdulaziz Hatem"],
    "Haiti": ["Danley Jean Jacques"],
    "Paraguay": [
        "Diego Gomez",
        "Julio Enciso",
        "Matias Galarza",
        "Damian Bobadilla",
    ],  # Galarza scored M32, Bobadilla M4
    "Curacao": ["Juninho Bacuna", "Leandro Bacuna"],
    "Sweden": [
        "Mattias Svanberg",
        "Yasin Ayari",
        "Anthony Elanga",
    ],  # Svanberg+Ayari M12; Elanga M33
    "Tunisia": ["Hannibal Mejbri", "Ali Abdi"],
    "New Zealand": ["Marko Stamenic", "Eli Just"],  # Just scored M16
    "Cape Verde": ["Jamiro Monteiro"],
    "Iraq": ["Amir Al-Ammari"],
    "DR Congo": ["Gael Kakuta", "Theo Bongonda"],
    "Uzbekistan": ["Abbosbek Fayzullaev"],  # scored M24
    "Panama": [
        "Adalberto Carrasquilla",
        "Eric Davis",
        "Ismael Diaz",
    ],  # Diaz 2025 Gold Cup top scorer
    "Turkey": ["Kerem Akturkoglu", "Arda Guler"],  # both scoring threats [sweep Jun23]
    "Jordan": ["Nizar Al-Rashdan"],  # scored M44 [sweep Jun23]
}
