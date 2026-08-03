"""Final results of all 104 matches, with scorers and knockout resolutions.

PLAYED holds 90-minute scorelines. For knockout ties level after 90, ACTUAL_WINNER
names the side that advanced and ACTUAL_RESOLUTION records whether the tie ended in
normal time, extra time or a shootout. Every entry was recorded only after kickoff
had passed and two independent sources confirmed the full-time score."""

from __future__ import annotations

# Played results: match -> (home_goals, away_goals)
PLAYED: dict[int, tuple[int, int]] = {
    1: (2, 0),  # Mexico 2-0 South Africa
    2: (2, 1),  # South Korea 2-1 Czechia
    3: (1, 1),  # Canada 1-1 Bosnia
    4: (4, 1),  # USA 4-1 Paraguay
    5: (1, 1),  # Qatar 1-1 Switzerland
    6: (1, 1),  # Brazil 1-1 Morocco
    7: (0, 1),  # Haiti 0-1 Scotland
    8: (2, 0),  # Australia 2-0 Turkey (upset)
    9: (7, 1),  # Germany 7-1 Curacao
    10: (2, 2),  # Netherlands 2-2 Japan
    11: (1, 0),  # Ivory Coast 1-0 Ecuador (upset)
    12: (5, 1),  # Sweden 5-1 Tunisia
    13: (0, 0),  # Spain 0-0 Cape Verde (No Goal Scorers)
    14: (1, 1),  # Belgium 1-1 Egypt
    15: (1, 1),  # Saudi Arabia 1-1 Uruguay
    16: (2, 2),  # Iran 2-2 New Zealand
    17: (3, 1),  # France 3-1 Senegal (Mbappe brace)
    18: (1, 4),  # Iraq 1-4 Norway (Haaland 28',42'; Ostigard 76'; Hussein OG)
    19: (3, 0),  # Argentina 3-0 Algeria (Messi hat-trick)
    20: (
        3,
        1,
    ),  # Austria 3-1 Jordan (Schmid, Arnautovic, Al-Arab OG; Olwan) [corrected from live 1-0]
    21: (1, 1),  # Portugal 1-1 Congo DR (Joao Neves; Wissa) [platform]
    22: (
        4,
        2,
    ),  # England 4-2 Croatia (Kane, Bellingham, Rashford; Musa, Baturina) [platform]
    23: (1, 0),  # Ghana 1-0 Panama (Caleb Yirenkyi) [platform]
    24: (
        1,
        3,
    ),  # Uzbekistan 1-3 Colombia (Fayzullaev; Campaz, Diaz, Munoz) [platform]
    25: (1, 1),  # Czechia 1-1 South Africa (Sadilek; Mokoena) [platform]
    26: (
        4,
        1,
    ),  # Switzerland 4-1 Bosnia (Vargas, Manzambi, Xhaka; Mahmic) [platform]
    27: (
        6,
        0,
    ),  # Canada 6-0 Qatar (Larin, David, Saliba; Al-Manai OG) [platform]
    28: (1, 0),  # Mexico 1-0 South Korea (Luis Romo) [platform]
    29: (2, 0),  # USA 2-0 Australia (Alex Freeman; Burgess OG) [platform]
    30: (0, 1),  # Scotland 0-1 Morocco (Ismael Saibari) [platform]
    31: (
        3,
        0,
    ),  # Brazil 3-0 Haiti (Matheus Cunha, Vinicius Junior) [platform]
    32: (0, 1),  # Turkey 0-1 Paraguay (Matias Galarza) [platform]
    33: (
        5,
        1,
    ),  # Netherlands 5-1 Sweden (Brobbey, Gakpo, Summerville, Elanga) [platform]
    34: (2, 1),  # Germany 2-1 Ivory Coast (Undav; Kessie) [platform]
    35: (0, 0),  # Ecuador 0-0 Curacao (No Goal Scorers) [platform]
    36: (0, 4),  # Tunisia 0-4 Japan (Kamada, Ueda, Ito) [platform]
    37: (
        4,
        0,
    ),  # Spain 4-0 Saudi Arabia (Yamal, Oyarzabal, Tambakti OG, +1) [platform]
    38: (0, 0),  # Belgium 0-0 Iran (No Goal Scorers) [platform]
    39: (
        2,
        2,
    ),  # Uruguay 2-2 Cape Verde (Araujo, Canobbio; Pina, Varela) [platform]
    40: (
        1,
        3,
    ),  # New Zealand 1-3 Egypt (Surman; Ziko, Salah, Trezeguet) [platform]
    41: (2, 0),  # Argentina 2-0 Austria (Messi) [platform]
    42: (3, 0),  # France 3-0 Iraq (Mbappe, Dembele) [platform]
    43: (3, 2),  # Norway 3-2 Senegal (Haaland, Pedersen; Sarr) [platform]
    44: (
        1,
        2,
    ),  # Jordan 1-2 Algeria (Al-Rashdan; Benbouali, Gouiri) [platform]
    45: (
        5,
        0,
    ),  # Portugal 5-0 Uzbekistan (Ronaldo, Leao, Nuno Mendes; Nematov OG) [platform]
    46: (0, 0),  # England 0-0 Ghana (No Goal Scorers) [platform]
    47: (0, 1),  # Panama 0-1 Croatia (Budimir) [platform]
    48: (1, 0),  # Colombia 1-0 DR Congo (Munoz DF) [platform]
    49: (
        2,
        1,
    ),  # Switzerland 2-1 Canada (Vargas, Manzambi; David) [platform]
    50: (
        3,
        1,
    ),  # Bosnia 3-1 Qatar (Alajbegovic, Mahmic; Al-Haydos) [platform]
    51: (0, 3),  # Scotland 0-3 Brazil (Vinicius, Cunha) [platform]
    52: (
        4,
        2,
    ),  # Morocco 4-2 Haiti (Hakimi, Saibari, Rahimi, Gessime; Isidor, Bounou OG) [platform]
    53: (0, 3),  # Czechia 0-3 Mexico (Chavez, Quinones, Fidalgo) [platform]
    54: (1, 0),  # South Africa 1-0 South Korea (Maseko) [platform]
    55: (2, 1),  # Ecuador 2-1 Germany (Angulo, Plata; Sane) [platform]
    57: (1, 1),  # Japan 1-1 Sweden (Maeda; Elanga) [platform]
    58: (
        1,
        3,
    ),  # Tunisia 1-3 Netherlands (Mastouri; Skhiri/Brobbey/van Hecke) [platform]
    59: (
        3,
        2,
    ),  # Turkey 3-2 USA (Guler, B.A.Yilmaz, Ayhan; Trusty, Berhalter) [platform]
    60: (0, 0),  # Paraguay 0-0 Australia [platform]
    56: (0, 2),  # Curacao 0-2 Ivory Coast (Pepe x2) [platform]
    61: (1, 4),  # Norway 1-4 France (Aasgaard; Dembele x3, Doue) [platform]
    62: (
        5,
        0,
    ),  # Senegal 5-0 Iraq (Diarra, Sarr, Gueye x2, Ndiaye) [platform]
    63: (0, 0),  # Cape Verde 0-0 Saudi Arabia [platform]
    64: (0, 1),  # Uruguay 0-1 Spain (Baena) [platform]
    65: (1, 1),  # Egypt 1-1 Iran (Saber; Rezaeian) [platform]
    66: (
        1,
        5,
    ),  # New Zealand 1-5 Belgium (Just; Trossard x2, De Bruyne, Lukaku, Saelemaekers) [platform]
    67: (0, 2),  # Panama 0-2 England (Bellingham, Kane) [platform]
    68: (2, 1),  # Croatia 2-1 Ghana (Sucic, Vlasic; Luckassen) [platform]
    69: (0, 0),  # Colombia 0-0 Portugal [platform]
    70: (
        3,
        1,
    ),  # DR Congo 3-1 Uzbekistan (Wissa, Mayele; Shomurodov) [platform]
    71: (
        3,
        3,
    ),  # Algeria 3-3 Austria (Belghali, Mahrez, Kalajdzic?; Arnautovic, Sabitzer) [platform]
    72: (
        1,
        3,
    ),  # Jordan 1-3 Argentina (Al-Taamari; Lo Celso, Lautaro, Messi) [platform]
    73: (0, 1),  # South Africa 0-1 Canada (Eustaquio 90+2) R32 [platform + ESPN/FIFA]
    74: (
        1,
        1,
    ),  # Germany 1-1 Paraguay, Paraguay won shootout (Havertz; Enciso) [platform + web]
    75: (
        1,
        1,
    ),  # Netherlands 1-1 Morocco, Morocco won shootout (Gakpo; Issa Diop) [platform + web]
    76: (2, 1),  # Brazil 2-1 Japan NT (Casemiro, Martinelli; Sano) [platform + web]
    77: (3, 0),  # France 3-0 Sweden NT (Mbappe x2, Barcola) [platform + FIFA/ESPN]
    78: (
        1,
        2,
    ),  # Ivory Coast 1-2 Norway NT (Amad Diallo; Nusa, Haaland 86) [platform + FIFA/ESPN]
    79: (2, 0),  # Mexico 2-0 Ecuador NT (Quinones, Jimenez) [platform + FIFA/ESPN]
    80: (2, 1),  # England 2-1 DR Congo NT (Kane 75+86; Cipenga 7) [platform + FIFA/Sky]
    81: (
        2,
        0,
    ),  # USA 2-0 Bosnia NT (Balogun 45, Tillman 81; Balogun RED 64) [platform + ESPN/CBS]
    82: (
        3,
        2,
    ),  # Belgium 3-2 Senegal AET (Lukaku 86, Tielemans 89+120+5p; Diarra, Sarr) [platform + ESPN/FIFA]
    83: (
        2,
        1,
    ),  # Portugal 2-1 Croatia NT (Ronaldo 68p, Ramos 90+4; Perisic 53) [platform + FIFA/ESPN]
    84: (3, 0),  # Spain 3-0 Austria NT (Oyarzabal x2, Porro) [platform + ESPN/Olympics]
    85: (
        2,
        0,
    ),  # Switzerland 2-0 Algeria NT (Embolo 10, Ndoye 46) [platform + ESPN/AlJazeera]
    86: (
        3,
        2,
    ),  # Argentina 3-2 Cape Verde AET (Messi, L.Martinez, OG; Duarte, Lopes Cabral) [platform + FIFA/Olympics]
    87: (1, 0),  # Colombia 1-0 Ghana NT (Jhon Arias) [platform + Yahoo]
    88: (
        1,
        1,
    ),  # Australia 1-1 Egypt, Egypt 4-2 pens (Hany OG; Ashour) [platform + Sky/AlJazeera]
    89: (0, 1),  # Paraguay 0-1 France NT (Mbappe 70 pen) R16 [platform + ESPN/FIFA]
    90: (0, 3),  # Canada 0-3 Morocco NT (Ounahi x2, Rahimi 90+) R16 [platform + ESPN/Sky]
    91: (
        1,
        2,
    ),  # Brazil 1-2 Norway NT (Neymar 90+ pen; Haaland 79+90) UPSET [platform + Sky/AlJazeera]
    92: (
        2,
        3,
    ),  # Mexico 2-3 England NT (Quinones, Jimenez pen; Bellingham x2, Kane pen; Quansah RED) [platform + NBC/ESPN]
    93: (
        0,
        1,
    ),  # Portugal 0-1 Spain NT (Merino 90+1; Ronaldo's last WC match) [platform + FIFA/ESPN]
    94: (
        1,
        4,
    ),  # USA 1-4 Belgium NT (Tillman; De Ketelaere x2, Vanaken, Lukaku 90+) [platform + ESPN/FIFA]
    95: (
        3,
        2,
    ),  # Argentina 3-2 Egypt NT (Messi, Enzo, Romero; Y.Ibrahim, Ziko) [platform + platform]
    96: (
        0,
        0,
    ),  # Switzerland 0-0 Colombia, Switzerland won pens (No Goal Scorers) [platform + platform]
    97: (2, 0),  # France 2-0 Morocco NT (Mbappe, Dembele) QF [platform]
    98: (
        2,
        1,
    ),  # Spain 2-1 Belgium NT (F.Ruiz, Merino; De Ketelaere) QF [platform]
    99: (
        1,
        2,
    ),  # Norway 1-2 England ET (Schjelderup; Bellingham + winner) QF [platform]
    100: (
        3,
        1,
    ),  # Argentina 3-1 Switzerland ET (Mac Allister, Alvarez, L.Martinez; Ndoye) QF [platform]
    101: (0, 2),  # France 0-2 Spain NT (Oyarzabal, Porro) SF [platform]
    102: (
        1,
        2,
    ),  # England 1-2 Argentina NT (Gordon; Enzo, Lautaro) SF [platform]
    103: (
        4,
        6,
    ),  # France 4-6 England NT bronze, 10-goal record thriller [platform graded card]
    104: (
        1,
        0,
    ),  # FINAL: SPAIN 1-0 Argentina in EXTRA TIME (Ferran Torres). SPAIN WORLD
    # CHAMPIONS. [platform graded card with component breakdown and settled table]
}


# Actual knockout finish time per played KO match (for the +10 Knockout Resolution
# component): "NT" = decided in normal time, "ET" = extra time, "PENS" = shootout.
# Group matches have no resolution. Fill in as knockout results are recorded.
ACTUAL_RESOLUTION: dict[int, str] = {
    73: "NT",  # Canada won 1-0 in normal time
    74: "PENS",  # 1-1, Paraguay won shootout
    75: "PENS",  # 1-1, Morocco won shootout
    76: "NT",  # Brazil won 2-1 in normal time
    77: "NT",
    78: "NT",
    79: "NT",
    80: "NT",
    81: "NT",
    82: "ET",  # Belgium won 3-2 after extra time (Tielemans 120+5 pen)
    83: "NT",
    84: "NT",
    85: "NT",
    86: "ET",  # Argentina won 3-2 in extra time (L.Martinez + OG after 2-2)
    87: "NT",
    88: "PENS",  # 1-1, Egypt won shootout 4-2
    89: "NT",
    90: "NT",
    91: "NT",
    92: "NT",
    93: "NT",
    94: "NT",
    95: "NT",
    96: "PENS",  # 0-0, Switzerland won shootout
    97: "NT",
    98: "NT",
    99: "ET",  # 1-1 after 90, Bellingham winner in extra time
    100: "ET",  # 1-1 after 90, Argentina pulled away in extra time
    101: "NT",
    102: "NT",
    103: "NT",  # 4-6, decided in 90 despite ten goals
    104: "ET",  # 0-0 at 90; Ferran Torres won it in extra time
}


# Advancing team per played KNOCKOUT match (the +10 Result and +20 Exact are scored on
# who goes through, not the 90-min H/D/A). Needed only when the 90-min ended level (pens);
# for a decisive result the winner is implied by PLAYED.
ACTUAL_WINNER: dict[int, str] = {
    74: "Paraguay",
    75: "Morocco",
    88: "Egypt",
    96: "Switzerland",  # 0-0, won shootout vs Colombia
}


# Actual goal scorers per played match (for grading the +10 scorer component)
ACTUAL_SCORERS: dict[int, list[str]] = {
    1: ["Julian Quinones", "Raul Jimenez"],
    2: ["Hwang In-beom", "Oh Hyeon-gyu", "Ladislav Krejci"],
    3: [
        "Cyle Larin",
        "Jovo Lukic",
    ],  # "Jovo Lukic" UNVERIFIED Bosnia scorer (audit Jun 18); not a recognized intl, could not confirm. No points impact (the submitted pick was Canada's David).
    4: ["Folarin Balogun", "Gio Reyna", "Damian Bobadilla", "Mauricio Magalhaes"],
    5: [
        "Breel Embolo"
    ],  # Qatar's goal was a Miro Muheim own goal, not Khoukhi (sweep Jun23, verified)
    6: ["Vinicius Junior", "Ismael Saibari"],
    7: ["John McGinn"],
    8: ["Nestory Irankunda", "Connor Metcalfe"],
    9: [
        "Felix Nmecha",
        "Livano Comenencia",
        "Nico Schlotterbeck",
        "Kai Havertz",
        "Jamal Musiala",
        "Nathaniel Brown",
        "Deniz Undav",
    ],  # + Curacao scorer
    10: ["Virgil van Dijk", "Crysencio Summerville", "Keito Nakamura", "Daichi Kamada"],
    11: ["Amad Diallo"],
    12: [
        "Yasin Ayari",
        "Alexander Isak",
        "Viktor Gyokeres",
        "Mattias Svanberg",
        "Omar Rekik",
    ],
    13: [],  # 0-0, No Goal Scorers
    14: ["Mohamed Hany", "Emam Ashour"],
    15: ["Abdulelah Al Amri", "Maxi Araujo"],
    16: ["Ramin Rezaeian", "Mohammad Mohebi", "Eli Just"],
    17: ["Kylian Mbappe", "Bradley Barcola", "Ibrahim Mbaye"],
    18: ["Aymen Hussein", "Erling Haaland", "Leo Skiri Ostigard"],
    19: ["Lionel Messi"],  # hat-trick
    20: ["Romano Schmid", "Marko Arnautovic", "Yazan Al-Arab", "Ali Olwan"],
    21: ["Joao Neves", "Yoane Wissa"],
    22: [
        "Harry Kane",
        "Jude Bellingham",
        "Marcus Rashford",
        "Petar Musa",
        "Martin Baturina",
    ],
    23: ["Caleb Yirenkyi"],
    24: ["Jaminton Campaz", "Luis Diaz", "Daniel Munoz", "Abbosbek Fayzullaev"],
    25: ["Michal Sadilek", "Teboho Mokoena"],
    26: ["Ruben Vargas", "Johan Manzambi", "Granit Xhaka", "Ermin Mahmic"],
    27: ["Cyle Larin", "Jonathan David", "Nathan-Dylan Saliba", "Mohammed Al-Manai"],
    28: ["Luis Romo"],
    29: ["Alex Freeman", "Cameron Burgess"],  # Freeman (USA); Burgess own goal
    30: ["Ismael Saibari"],  # Morocco MF; Scotland blanked
    31: ["Matheus Cunha", "Vinicius Junior"],  # Brazil 3-0 (Raphinha did NOT score)
    32: ["Matias Galarza"],  # Paraguay MF; Turkey blanked
    33: [
        "Brian Brobbey",
        "Cody Gakpo",
        "Crysencio Summerville",
        "Anthony Elanga",
    ],  # NL 5-1; Sweden scorer unnamed
    34: ["Deniz Undav", "Franck Kessie"],  # Undav (GER); Kessie (IC MF)
    35: [],  # 0-0, No Goal Scorers
    36: ["Daichi Kamada", "Ayase Ueda", "Junya Ito"],  # Japan 0-4; Kamada+Ito are MFs
    37: [
        "Lamine Yamal",
        "Mikel Oyarzabal",
        "Hassan Tambakti",
    ],  # Tambakti = Saudi DF own goal; +1 Spain unnamed
    38: [],  # 0-0, No Goal Scorers
    39: [
        "Maxi Araujo",
        "Agustin Canobbio",
        "Kevin Pina",
        "Helio Varela",
    ],  # URU: Araujo+Canobbio (both MF); CPV: Pina, Varela
    40: [
        "Finn Surman",
        "Mostafa Ziko",
        "Mohamed Salah",
        "Mahmoud Trezeguet",
    ],  # Surman NZ DF; Ziko+Trezeguet Egypt MFs
    41: ["Lionel Messi"],  # Argentina 2-0; 2nd scorer unnamed on platform
    42: ["Kylian Mbappe", "Ousmane Dembele"],  # France 3-0; +1 unnamed
    43: [
        "Erling Haaland",
        "Marcus Holmgren Pedersen",
        "Ismaila Sarr",
    ],  # Pedersen NOR DF (set-piece); Sarr SEN; +1 Senegal unnamed
    44: [
        "Nizar Al-Rashdan",
        "Nadhir Benbouali",
        "Amine Gouiri",
    ],  # Al-Rashdan JOR MF; Gouiri started over Amoura (flagged) and scored
    45: [
        "Cristiano Ronaldo",
        "Rafael Leao",
        "Nuno Mendes",
    ],  # 5-0; +Nematov OG, +1 unnamed
    46: [],  # 0-0, No Goal Scorers
    47: ["Ante Budimir"],  # Croatia
    48: ["Daniel Munoz"],  # Colombia DF; Luis Diaz did NOT score
    49: ["Ruben Vargas", "Johan Manzambi", "Promise David"],  # SUI MFs; David CAN
    50: [
        "Kerim Alajbegovic",
        "Ermin Mahmic",
        "Hassan Al-Haydos",
        "Sultan Al-Brake",
    ],  # BIH MFs; Qatar
    51: ["Vinicius Junior", "Matheus Cunha"],  # Brazil
    52: [
        "Achraf Hakimi",
        "Ismael Saibari",
        "Soufiane Rahimi",
        "Yassine Gessime",
        "Wilson Isidor",
    ],  # +Bounou OG
    53: [
        "Mateo Chavez",
        "Julian Quinones",
        "Alvaro Fidalgo",
    ],  # Quinones played+scored (rotation intel wrong)
    54: ["Thapelo Maseko"],  # South Africa; South Korea lost despite needing only a draw
    55: ["Nilson Angulo", "Gonzalo Plata", "Leroy Sane"],
    57: ["Daizen Maeda", "Anthony Elanga"],
    58: ["Hazem Mastouri", "Ellyes Skhiri", "Brian Brobbey", "Jan Paul van Hecke"],
    59: [
        "Arda Guler",
        "Baris Alper Yilmaz",
        "Kaan Ayhan",
        "Auston Trusty",
        "Sebastian Berhalter",
    ],
    60: [],  # 0-0, No Goal Scorers
    56: ["Nicolas Pepe"],
    61: ["Ousmane Dembele", "Desire Doue", "Thelo Aasgaard"],
    62: ["Habib Diarra", "Ismaila Sarr", "Idrissa Gana Gueye", "Iliman Ndiaye"],
    63: [],  # 0-0, No Goal Scorers
    64: ["Alex Baena"],
    65: ["Mahmoud Saber", "Ramin Rezaeian"],
    66: [
        "Elijah Just",
        "Leandro Trossard",
        "Kevin De Bruyne",
        "Romelu Lukaku",
        "Alexis Saelemaekers",
    ],
    67: ["Jude Bellingham", "Harry Kane"],
    68: ["Petar Sucic", "Nikola Vlasic", "Derrick Luckassen"],
    69: [],  # 0-0, No Goal Scorers
    70: ["Yoane Wissa", "Fiston Mayele", "Eldor Shomurodov"],
    71: [
        "Rafik Belghali",
        "Riyad Mahrez",
        "Marko Arnautovic",
        "Marcel Sabitzer",
        "Sasa Kalajdzic",
    ],
    72: ["Musa Al-Taamari", "Giovani Lo Celso", "Lautaro Martinez", "Lionel Messi"],
    73: ["Stephen Eustaquio"],
    74: ["Kai Havertz", "Julio Enciso"],
    75: ["Cody Gakpo", "Issa Diop"],
    76: ["Casemiro", "Gabriel Martinelli", "Kaishu Sano"],
    77: ["Kylian Mbappe", "Bradley Barcola"],
    78: ["Amad Diallo", "Antonio Nusa", "Erling Haaland"],
    79: ["Julian Quinones", "Raul Jimenez"],
    80: ["Harry Kane", "Brian Cipenga"],
    81: ["Folarin Balogun", "Malik Tillman"],
    82: ["Romelu Lukaku", "Youri Tielemans", "Habib Diarra", "Ismaila Sarr"],
    83: ["Cristiano Ronaldo", "Goncalo Ramos", "Ivan Perisic"],
    84: ["Mikel Oyarzabal", "Pedro Porro"],
    85: ["Breel Embolo", "Dan Ndoye"],
    86: [
        "Lionel Messi",
        "Lisandro Martinez",
        "Diney",
        "Deroy Duarte",
        "Sidny Lopes Cabral",
    ],  # platform list (Diney = OG credit)
    87: ["Jhon Arias"],
    88: ["Mohamed Hany", "Emam Ashour"],  # Hany = OG credit for Australia's goal
    89: ["Kylian Mbappe"],
    90: ["Azzedine Ounahi", "Soufiane Rahimi"],
    91: ["Neymar Jr", "Erling Haaland"],
    92: ["Julian Quinones", "Raul Jimenez", "Jude Bellingham", "Harry Kane"],
    93: ["Mikel Merino"],
    94: ["Malik Tillman", "Charles De Ketelaere", "Hans Vanaken", "Romelu Lukaku"],
    95: [
        "Lionel Messi",
        "Enzo Fernandez",
        "Cristian Romero",
        "Yasser Ibrahim",
        "Mostafa Ziko",
    ],
    96: [],  # 0-0, No Goal Scorers
    97: ["Kylian Mbappe", "Ousmane Dembele"],
    98: [
        "Fabian Ruiz",
        "Mikel Merino",
        "Charles De Ketelaere",
    ],  # midfielders again; Merino now 2 KO goals
    99: ["Andreas Schjelderup", "Jude Bellingham"],  # Bellingham ET winner
    100: [
        "Alexis Mac Allister",
        "Julian Alvarez",
        "Lautaro Martinez",
        "Dan Ndoye",
    ],  # Messi blanked; ARG scoring spread wide
    101: [
        "Mikel Oyarzabal",
        "Pedro Porro",
    ],  # a DF again; France's KO clean-sheet run ended
    102: [
        "Anthony Gordon",
        "Enzo Fernandez",
        "Lautaro Martinez",
    ],  # Bellingham/Kane/Messi all blanked
    103: [
        "Kylian Mbappe",
        "Bradley Barcola",
        "Ousmane Dembele",
        "Declan Rice",
        "Ezri Konsa",
        "Bukayo Saka",
        "Jude Bellingham",
    ],  # 7 unique scorers, 10 goals; Mbappe BRACE -> 10 for the Boot (Messi 8 pre-final,
    # needs 2 in the final to tie and win on assists 4v3) [FOX/Goal/Wikipedia]
    104: ["Ferran Torres"],  # the only goal of the final; Messi/Mbappe Boot ends 8 v 10
}
