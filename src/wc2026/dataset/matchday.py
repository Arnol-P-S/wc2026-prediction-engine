"""Per-match overlays applied on the day: availability, leans and research notes.

LINEUP_OUT drops players who were confirmed benched or injured, SUSPENDED drops
them for cards, and LINEUP_IN elevates a surprise starter. DEFENSE_ADJUST raises a
team's concession rate when a first-choice centre-back or keeper was confirmed out.
MATCH_SCORER_LEAN overrides a team's lead scorer for one match, and MATCH_NOTES
carries the human research summary surfaced in the workbook."""

from __future__ import annotations

# R16 availability (Jul 3-4, two-source): Paqueta OUT (thigh); Alderete (PAR CB) out ->
# France scores more; Balogun ban already in SUSPENDED[94], Pepi elevated to USA pool.
# M90 CONFIRMED XI (whoscored Jul4): Saibari starts up top, El Kaabi on the bench.
# Team news: M97 Morocco Saibari OUT (hamstring, off vs Canada; En-Nesyri not in squad at
# all - not in our pool). M100 Switzerland Manzambi OUT (knee), Argentina Messi = lead
# (Alvarez/Lautaro cold: 0 and 1 goal). M99 Quansah already SUSPENDED; Rice one from SF ban.
# Aymen Hussein (Iraq) groin injury vs France, likely OUT -> Al-Hamadi leads the line.
# Confirmed team news for the Jun 27 slate (two-source):
#   Amoura (Algeria) hamstring OUT -> Gouiri leads the line.
#   Cristian Romero (Argentina) knee injury, out.
# === Round of 32 availability (Jun28 research) ===
# M73 SA Themba Zwane: red-card ban (appeal lost). NB: group-stage yellows are wiped
# for R32, so no single-yellow accumulation bans carry over among these 32 teams.
# R32 audit (Jun28, two-source) confirmed absences -> drop from scorer_options:
#   M74 Schlotterbeck (ankle, out rest of WC; Rudiger replaces, no DEFENSE_ADJUST)
#   M76 Kubo (knee, out)  M77 Hien (already DEFENSE_ADJUST)  M88 Fatouh (hamstring tear)
LINEUP_OUT: dict[int, list[str]] = {
    # Injury/availability, verified team news Jun 20 (genuine sources: ESPN injury tracker,
    # Sports Mole, RotoWire previews). Drops these players from that match's scorer options.
    33: [
        "Memphis Depay"
    ],  # NED: fitness doubt, projected to start on the bench vs Sweden
    36: ["Takefusa Kubo"],  # JPN: knee injury vs NED, ruled OUT of matchday 2
    38: [
        "Romelu Lukaku"
    ],  # BEL: coach Garcia "can't start a game" (hamstring, 64 min all season); sub only vs Iran (Jun 21 ESPN/Fox)
    51: ["Raphinha"],  # BRA hamstring (Casemiro/Neymar rested, non-scorers)
    52: ["Duckens Nazon"],  # HAI primary scorer injured
    53: ["Raul Jimenez", "Julian Quinones", "Luis Romo"],  # MEX qualified, heavy rotation
    54: ["Oh Hyeon-gyu"],  # KOR rested (needs only a draw)
    55: [
        "Kai Havertz",
        "Jamal Musiala",
        "Florian Wirtz",
        "Leroy Sane",
        "Serge Gnabry",
    ],  # GER massive rotation
    56: ["Jurgen Locadia"],  # CUR injured
    57: ["Takefusa Kubo", "Kaoru Mitoma"],  # JPN injured
    58: [
        "Cody Gakpo",
        "Crysencio Summerville",
        "Frenkie de Jong",
    ],  # NED qualified, rotation
    59: [
        "Christian Pulisic",
        "Weston McKennie",
        "Malik Tillman",
    ],  # USA dead rubber B-team
    60: ["Matias Galarza"],  # PAR rotation
    # Aymen Hussein (Iraq) groin injury vs France, likely OUT -> Al-Hamadi leads the line.
    62: ["Aymen Hussein"],
    # Confirmed team news for the Jun 27 slate (two-source):
    #   Amoura (Algeria) hamstring OUT -> Gouiri leads the line.
    #   Cristian Romero (Argentina) knee injury, out.
    71: ["Mohamed Amoura"],
    # Confirmed team news for the Jun 27 slate (two-source):
    #   Amoura (Algeria) hamstring OUT -> Gouiri leads the line.
    #   Cristian Romero (Argentina) knee injury, out.
    72: ["Cristian Romero"],
    # === Round of 32 availability (Jun28 research) ===
    # M73 SA Themba Zwane: red-card ban (appeal lost). NB: group-stage yellows are wiped
    # for R32, so no single-yellow accumulation bans carry over among these 32 teams.
    73: ["Themba Zwane"],
    74: ["Nico Schlotterbeck"],
    76: ["Takefusa Kubo"],
    77: ["Isak Hien"],
    88: ["Ahmed Fatouh"],
    # M90 CONFIRMED XI (whoscored Jul4): Saibari starts up top, El Kaabi on the bench.
    90: ["Ayoub El Kaabi"],
    # R16 availability (Jul 3-4, two-source): Paqueta OUT (thigh); Alderete (PAR CB) out ->
    # France scores more; Balogun ban already in SUSPENDED[94], Pepi elevated to USA pool.
    91: ["Lucas Paqueta"],
    # Team news: M97 Morocco Saibari OUT (hamstring, off vs Canada; En-Nesyri not in squad at
    # all - not in our pool). M100 Switzerland Manzambi OUT (knee), Argentina Messi = lead
    # (Alvarez/Lautaro cold: 0 and 1 goal). M99 Quansah already SUSPENDED; Rice one from SF ban.
    97: ["Ismael Saibari"],
    # Team news: M97 Morocco Saibari OUT (hamstring, off vs Canada; En-Nesyri not in squad at
    # all - not in our pool). M100 Switzerland Manzambi OUT (knee), Argentina Messi = lead
    # (Alvarez/Lautaro cold: 0 and 1 goal). M99 Quansah already SUSPENDED; Rice one from SF ban.
    100: ["Johan Manzambi"],
}


LINEUP_IN: dict[int, tuple[str, str]] = {
    59: ("Ricardo Pepi", "USA"),  # lone striker in rotated USA XI (Pulisic out)
    94: ("Ricardo Pepi", "USA"),
}


# Suspensions carried into R32 (red / 2nd-yellow in the LAST group match only; group
# single-yellows are wiped): M74 Diego Gomez (2nd yellow vs Australia), M88 Mohanad Lashin.
# M81: Balogun straight red (64') -> banned for the R16, M94 USA vs Belgium (both known).
# He is USA's lead scorer option; scorer pick shifts to Pulisic/Tillman when M94 is wired.
# M92: Quansah straight red (Azteca) -> banned for QF M99 vs Norway. Rotation CB, not a
# scorer option; England CB depth (Stones/Guehi/Konsa) covers, fresh M99 line will price it.
# Rice picked up a KO yellow in M92 (one booking from an SF ban). Bellingham NOT booked.
# M102 ATGS card NOT POSTED yet (Pinnacle/Bovada/Kambi checked Jul 12; expected Jul 13-14).
# Re-pull before kickoff; until then Argentina/England scorers run model-only.
# Quansah's R16 red drew a TWO-match FIFA ban (ESPN/AlJazeera/Yahoo): missed QF AND misses
# the SF. Not a scorer option; England back line already reshaped without him and the
# VERIFIED market line prices it (no DEFENSE_ADJUST). Henderson (broken arm) out, not a
# scorer option. Rice gastro+hamstring doubt but expected to play. Tchouameni (thigh)
# doubt for France (Kone deputises); N.Williams (groin) may not start for Spain.
# All single yellows WIPED after QF (confirmed): zero accumulation risk into SF/final.
SUSPENDED: dict[int, list[str]] = {
    50: ["Tarik Muharemovic", "Assim Madibo", "Homam Ahmed"],
    53: ["Pavel Sulc"],
    54: ["Teboho Mokoena", "Themba Zwane"],
    60: ["Miguel Almiron"],  # red card vs Turkey (M32) -> banned M60 [sweep Jun23]
    # Suspensions carried into R32 (red / 2nd-yellow in the LAST group match only; group
    # single-yellows are wiped): M74 Diego Gomez (2nd yellow vs Australia), M88 Mohanad Lashin.
    74: ["Diego Gomez"],
    # Suspensions carried into R32 (red / 2nd-yellow in the LAST group match only; group
    # single-yellows are wiped): M74 Diego Gomez (2nd yellow vs Australia), M88 Mohanad Lashin.
    88: ["Mohanad Lashin"],
    # M81: Balogun straight red (64') -> banned for the R16, M94 USA vs Belgium (both known).
    # He is USA's lead scorer option; scorer pick shifts to Pulisic/Tillman when M94 is wired.
    94: ["Folarin Balogun"],
    # M92: Quansah straight red (Azteca) -> banned for QF M99 vs Norway. Rotation CB, not a
    # scorer option; England CB depth (Stones/Guehi/Konsa) covers, fresh M99 line will price it.
    # Rice picked up a KO yellow in M92 (one booking from an SF ban). Bellingham NOT booked.
    99: ["Jarell Quansah"],
    # M102 ATGS card NOT POSTED yet (Pinnacle/Bovada/Kambi checked Jul 12; expected Jul 13-14).
    # Re-pull before kickoff; until then Argentina/England scorers run model-only.
    # Quansah's R16 red drew a TWO-match FIFA ban (ESPN/AlJazeera/Yahoo): missed QF AND misses
    # the SF. Not a scorer option; England back line already reshaped without him and the
    # VERIFIED market line prices it (no DEFENSE_ADJUST). Henderson (broken arm) out, not a
    # scorer option. Rice gastro+hamstring doubt but expected to play. Tchouameni (thigh)
    # doubt for France (Kone deputises); N.Williams (groin) may not start for Spain.
    # All single yellows WIPED after QF (confirmed): zero accumulation risk into SF/final.
    102: ["Jarell Quansah"],
}


# Confirmed first-choice defensive absences -> opponent scores more (re-clamped 0.8-1.35):
# M77 Sweden CB Isak Hien OUT (hamstring, tournament); M88 Egypt LB Fatouh OUT + CB
# Abdelmonem doubt. M88 Salah (hamstring, off 57' vs Iran) is a DOUBT for Jul3 -> confirm
# ~1h pre-kickoff and add to LINEUP_OUT if ruled out (he is Egypt's primary scorer).
DEFENSE_ADJUST: dict[int, dict[str, float]] = {
    50: {"Bosnia": 1.08},  # CB Muharemovic suspended
    51: {"Scotland": 1.08},  # CB McKenna injured
    55: {"Germany": 1.15},  # CB Schlotterbeck out + Neuer rested + mass rotation
    56: {"Ivory Coast": 1.08},  # CB N'Dicka injured
    # Confirmed first-choice defensive absences -> opponent scores more (re-clamped 0.8-1.35):
    # M77 Sweden CB Isak Hien OUT (hamstring, tournament); M88 Egypt LB Fatouh OUT + CB
    # Abdelmonem doubt. M88 Salah (hamstring, off 57' vs Iran) is a DOUBT for Jul3 -> confirm
    # ~1h pre-kickoff and add to LINEUP_OUT if ruled out (he is Egypt's primary scorer).
    77: {"Sweden": 1.08},
    # Confirmed first-choice defensive absences -> opponent scores more (re-clamped 0.8-1.35):
    # M77 Sweden CB Isak Hien OUT (hamstring, tournament); M88 Egypt LB Fatouh OUT + CB
    # Abdelmonem doubt. M88 Salah (hamstring, off 57' vs Iran) is a DOUBT for Jul3 -> confirm
    # ~1h pre-kickoff and add to LINEUP_OUT if ruled out (he is Egypt's primary scorer).
    88: {"Egypt": 1.08},
    89: {"Paraguay": 1.08},
}


# Scorer leans from ATGS cards: Messi -225 (Alvarez unpriced-shorter no more), Saibari +170
# leads Morocco with En-Nesyri benched.
MATCH_SCORER_LEAN: dict[int, tuple[str, str]] = {
    4: ("Christian Pulisic", "USA"),
    6: ("Vinicius Junior", "Brazil"),
    9: ("Kai Havertz", "Germany"),
    14: ("Kevin De Bruyne", "Belgium"),
    19: ("Lionel Messi", "Argentina"),
    29: ("Christian Pulisic", "USA"),
    30: ("Brahim Diaz", "Morocco"),
    34: ("Kai Havertz", "Germany"),
    38: ("Kevin De Bruyne", "Belgium"),
    41: ("Lionel Messi", "Argentina"),
    47: ("Ante Budimir", "Croatia"),
    51: ("Vinicius Junior", "Brazil"),
    52: ("Ismael Saibari", "Morocco"),  # in-form: scored M6+M30, was missing from pool
    55: (
        "Deniz Undav",
        "Germany",
    ),  # Undav (0.70 g/g) scored M34, outranks Havertz (0.41)
    56: ("Amad Diallo", "Ivory Coast"),
    58: ("Cody Gakpo", "Netherlands"),
    59: ("Christian Pulisic", "USA"),
    66: ("Kevin De Bruyne", "Belgium"),
    70: ("Yoane Wissa", "DR Congo"),
    72: ("Lautaro Martinez", "Argentina"),
    75: (
        "Ismael Saibari",
        "Morocco",
    ),  # top scorer (3); above 0-goal El Kaabi [R32 audit]
    86: (
        "Lionel Messi",
        "Argentina",
    ),  # scored all ARG group goals, pen taker, shortest ATGS [R32 audit]
    90: ("Ismael Saibari", "Morocco"),
    95: ("Lionel Messi", "Argentina"),
    100: ("Lionel Messi", "Argentina"),
}


# Qualification scenarios going into MD3 finals (standings computed from PLAYED; top 2 + 8 best 3rd advance).
MATCH_NOTES: dict[int, str] = {
    3: "Canada favored at home but Davies is OUT; Bosnia conceded 2 in 240 playoff mins (beat Italy), so 1-0/1-1 territory. | Scorer lean: Jonathan David",
    4: "USA favored (FanDuel -105, Kalshi 50%) but Paraguay unbeaten in 8 incl Brazil/Argentina; low block means tight 1-0/2-1 USA range. | Scorer lean: Christian Pulisic (USA)",
    5: "Switzerland huge favorites (Kalshi 81%); Qatar lost 3 of last 4 and leak goals. Market leans controlled Swiss win, under 2.5. | Scorer lean: Breel Embolo",
    6: "Brazil clear favourites but Neymar out (calf); under 2.5 priced, Morocco AFCON champs with Aguerd missing. Lean 2-0/2-1 Brazil. | Scorer lean: Vinicius Jr",
    7: "Scotland -225, Gilmour out but McTominay fit; Haiti deep block, Forebet top score Scotland 1-0. Set pieces the route in. | Scorer lean: Scott McTominay",
    8: "Turkey clear favorite (bet365 -125, Kalshi 58%); Guler/Yildiz creativity vs AUS block, under 2.5 widely tipped, 1-0/2-0 Turkey. | Scorer lean: Kenan Yildiz (Turkey)",
    9: "Germany -2000 FanDuel, Dimers 88.8%; Curacao WC debut low block, 3-0 model favorite, Over 4.5 lean. Gnabry out, no impact. | Scorer lean: Kai Havertz",
    10: "NED favored but Japan in red-hot form; NED missing Timber/Simons, GK Verbruggen doubtful, Japan missing Mitoma. Open game likely. | Scorer lean: Memphis Depay",
    11: "Kalshi 41/34/28 Ecuador; IC had 10 qualifying clean sheets, Haller omitted; under 2.5 consensus, 1-0 Ecuador or draw. | Scorer lean: Enner Valencia",
    12: "Gyokeres-Isak firepower vs Tunisia's zero-goals-conceded qualifying block; low-scoring, one-moment game leaning Sweden. | Scorer lean: Viktor Gyokeres",
    13: "Kalshi 90.5% Spain; supercomputer top score 2-0 (15.4%). Yamal capped at ~15 min, Oyarzabal leads line. CPV debutants. | Scorer lean: Mikel Oyarzabal",
    14: "Belgium ~58% per bet365/Dimers; Doku vs Egypt full-backs is the mismatch; Salah just back from hamstring tear, sharpness doubt. Lean 2-0. | Scorer lean: Kevin De Bruyne",
    15: "bet365 Uruguay -200; model 66.6%, top score 1-0 URU. Saudi sacked Renard in April; Araujo likely out for Uruguay. | Scorer lean: Darwin Nunez",
    16: "Iran ~53% (bet365 -118, Kalshi 54%); both books and models lean Under 2.5; Iran 1-0 is the modal correct score. | Scorer lean: Mehdi Taremi",
    17: "France -225 (bet365) with Dembele/Saliba fit; Senegal carry Koulibaly/Sarr doubts. 2-0 or 2-1 France most likely. | Scorer lean: Kylian Mbappe",
    18: "Norway -450 (bet365); 8/8 qualifying wins, 37 goals. Haaland vs untested Iraq block points to 3-0 type Norway win. | Scorer lean: Erling Haaland",
    19: "Argentina ~70% (Kalshi 71%, bet365 -239); Messi fit after hamstring scare; Algeria sit deep, 2-0 Argentina is the modal score (14.1%) | Scorer lean: Lionel Messi",
    20: "Austria ~71-74% favorites; Jordan debutants missing Al-Naimat (ACL) and Sabra; Austria win-to-nil 39.8%, 2-0 modal | Scorer lean: Marko Arnautovic",
    21: "Portugal ~74% (bet365 -371, Kalshi 77%); models converge on 2-0. DRC compact but lost final warm-up; Ronaldo fit and on pens. | Scorer lean: Cristiano Ronaldo",
    22: "England -138 (bet365), Kalshi 57/26/17; Croatia tight via Modric control but England pace wide vs ageing midfield. Lean 2-1/2-0 England. | Scorer lean: Harry Kane",
    23: "Ghana +100 but Kudus OUT of tournament; Panama low block + set pieces. Model top score 1-1 (12.4%). Semenyo pace is the edge. | Scorer lean: Antoine Semenyo",
    24: "Colombia ~67% (bet365 -250); Azteca altitude the leveler, Dimers top score 1-0. Diaz/Arias in form vs debutant Uzbek defense. | Scorer lean: Luis Diaz",
    25: "SA missing Sithole+Zwane (reds vs Mexico); Czech set-piece edge, 7 corner goals in qualifying; DK -160; lean 2-0 or 1-0 Czechia | Scorer lean: Patrik Schick",
    26: "Swiss midfield control vs Bosnia low block; Bosnia's playoff defense makes a tight 1-0 Swiss or 1-1 most likely. | Scorer lean: Breel Embolo",
    27: "Banker fixture: Canada -320 (DK) at BC Place vs group's weakest defense; Davies targeted return adds thrust. No draw price found. | Scorer lean: Jonathan David",
    28: "Mexico -115 at home but Montes suspended; Korea 0-0 opener, sits deep, under 2.5 favored; lean 2-1 or 1-0 Mexico, 1-1 live | Scorer lean: Raul Jimenez",
    29: "USA -136 at home in Seattle vs creation-poor Australia (17 WC debutants); narrow USA win, 1-0 or 2-0. AUS striker Toure fitness doubt. | Scorer lean: Christian Pulisic (USA)",
    30: "Polymarket: Morocco 50%, Scotland 23%; swing game for 2nd place, tight and low scoring, 1-1 a popular pick. Hakimi the mismatch. | Scorer lean: Brahim Diaz",
    31: "Most lopsided line of the group (Brazil 1.06-1.07); Neymar targeted to return here. Goal volume is the only question, lean 3-0. | Scorer lean: Raphinha",
    32: "Coin-flip lean Turkey (2.20 vs 3.50); Paraguay 9 clean sheets in 20, model tops 1-1 (13%) then Turkey 1-0 (12%). Draw is live. | Scorer lean: Kenan Yildiz (Turkey)",
    33: "Dutch attack (27 goals in 8 qualifiers) vs Sweden with no clean sheet in 11 games; NED clear favorite at DK -155. | Scorer lean: Memphis Depay",
    34: "Polymarket 64% Germany; IC the only real group threat but Guessand injured, Haller out; 2-0/2-1 Germany lean. | Scorer lean: Kai Havertz",
    35: "Ecuador 1.27 best price, model 79%; spine of Caicedo/Pacho/Hincapie vs WC minnow, Over 2.5 favored; 2-0 or 3-0. | Scorer lean: Enner Valencia",
    36: "Japan -140 baseline win but Tunisia's elite low block and Under 2.5 pricing point to a narrow 1-0 type game. | Scorer lean: Ayase Ueda",
    37: "BetOnline -500/+700/+1400, DK -1000. Rodri-Yamal-Williams vs all-domestic Saudi squad; Under 3.5 favored, 2-0/3-0 zone. | Scorer lean: Mikel Oyarzabal",
    38: "Belgium ~67% (1.45/4.70/8.0); Iran low block scores 0.72 goals/WC game, counters via Taremi only out. Lean Belgium 2-0. | Scorer lean: Kevin De Bruyne",
    39: "ESPN BET -225/+360/+650, total 2.5. Bielsa press vs compact CPV; Uruguay drew 3 of last 5 friendlies, lean 2-0/1-0. | Scorer lean: Darwin Nunez",
    40: "Egypt ~56% (-140, draw +290, NZ +400); Salah+Marmoush vs aging NZ back line, under-shaded total. Lean Egypt 2-0 or 1-0. | Scorer lean: Mohamed Salah",
    41: "Group decider; Argentina ~58% but Austria's press (PPDA 7.1, beat Germany twice) keeps it close; draw live at ~25%, lean 2-1 | Scorer lean: Lionel Messi",
    42: "Betfair France 1/8; biggest gap in the group, damage-limitation game for Iraq. France clean-sheet win, 3-0 lean. | Scorer lean: Kylian Mbappe",
    43: "The second-place final: Norway 11/10 (bet365). KickOff top scoreline 1-1 (12%); Haaland vs Senegal clean-sheet machine. | Scorer lean: Erling Haaland",
    44: "Algeria's banker game (~60-62%, Polymarket 61c); Amoura in transition vs Jordan's depleted attack; 2-0 or 2-1 Algeria lean | Scorer lean: Mohamed Amoura",
    45: "Portugal ~77% (best odds 1.27, market 81.5% two-way). Uzbek low block vs Portugal's creators; 2-0 the value scoreline. | Scorer lean: Cristiano Ronaldo",
    46: "England ~74% implied (1.30 best price); Ghana missing Kudus and Djiku, deep block vs Kane/Saka set-piece and box power. Lean 2-0. | Scorer lean: Harry Kane",
    47: "Croatia 1.55 favorites; Panama block makes it patient, Budimir aerial threat the route through. Lean 1-0/2-0 Croatia, draw live. | Scorer lean: Ante Budimir",
    48: "Colombia ~62% (consensus 1.45-1.48). DRC physical but blunt in attack; Diaz 1v1 vs DRC backline the key mismatch. Lean 2-0. | Scorer lean: Luis Diaz",
    49: "Both THROUGH (4 pts), playing for 1st. Canada top on GD + host edge in Vancouver (draw keeps them top); Swiss win tops group. Full strength, Over. | Scorer lean: Embolo / J.David",
    50: "MUST-WIN shootout: a DRAW eliminates BOTH. Leaky defenses (Qatar 7.8 xGA), Bosnia missing CB, Qatar 2 mids suspended. All-out, Over 2.5. | Scorer lean: Dzeko / Afif",
    51: "Brazil through, managing for top spot (GD vs Morocco); Raphinha out, Casemiro/Neymar rested. Scotland need a draw, sit deep. Controlled, Under 2.5. | Scorer lean: McTominay / Vinicius",
    52: "Morocco through but chasing GD to WIN group, foot on the gas; Haiti eliminated, open. Over 2.5. | Scorer lean: Saibari",
    53: "Mexico ALREADY group winners, HEAVY rotation (Ochoa farewell; Jimenez/Alvarez/Quinones/Romo out). Czechia need a result. Under 2.5. | Scorer lean: Schick / S.Gimenez",
    54: "South Korea need only a DRAW, low-block + counter. South Africa must win, missing Mokoena + Zwane (susp). Under 2.5. | Scorer lean: Foster / Son",
    55: "Germany ALREADY group winners, MASSIVE rotation (Neuer/Havertz/Musiala/Wirtz/Sane out; CB Schlotterbeck injured). Ecuador can push at home. | Scorer lean: Valencia / Undav",
    56: "Ivory Coast need only a DRAW, manage it, rotated + CB N'Dicka out. Curacao eliminated. Heavy fav but measured. | Scorer lean: No Goal Scorers (CUR) / Diallo",
    57: "Japan need only a DRAW, can coast, missing Endo/Kubo/Mitoma. Sweden eliminated, free-swinging. Over 2.5. | Scorer lean: Ueda / Gyokeres",
    58: "Netherlands ALREADY through, rotation (Gakpo/De Jong/Summerville rested) for GD only. Tunisia eliminated. | Scorer lean: Mejbri / Depay",
    59: "DEAD RUBBER: USA group winners locked, B-team (Pulisic out; McKennie/Dest/Adams rested). Turkey full strength, must-win for 3rd. HIGH variance. | Scorer lean: Yildiz / Pepi",
    60: "Paraguay MUST WIN (draw eliminates), all-out vs Alfaro low-block; Almiron suspended. Australia need a point. Draw live (40%), Under 2.5. | Scorer lean: Enciso / Irankunda",
    61: "Group I MD3: BOTH already qualified (France 6/+5, Norway 6/+4); decides top spot only. France top with a draw, Norway must win or swing GD. Mild rotation risk both; odds still start Haaland/Mbappe. | ATGS-anchored.",
    62: "Group I MD3: both on 0 pts. Senegal (-3 GD) need a big win for a faint best-third spot; Iraq (-6) effectively out. Aymen Hussein (groin) likely OUT, Al-Hamadi leads Iraq.",
    63: "Group H MD3: Cape Verde (2pts, GD0) qualify with a draw, win clinches a debut R32; Saudi (1pt, -4) must win. Both motivated, Saudi chase goals.",
    64: "Group H MD3: Spain (4pts, +4) top with win/draw and may rotate after the 4-0; Uruguay (2pts) need a point and to match Cape Verde. Nunez rotation risk.",
    65: "Group G MD3: Egypt (4pts) qualify and likely top with a draw, Salah expected to start regardless; Iran (2pts) must win to control their fate.",
    66: "Group G MD3: Belgium (2pts) must win (or draw if Iran lose) to advance; NZ (1pt) need a decisive win. Lukaku fit and expected to start; Belgium CB Ngoy suspended (red).",
    67: "Group L MD3: England (4pts, +2) likely through and may rotate; Panama (0pts) need a win plus favours, faint hope.",
    68: "Group L MD3: Ghana (4pts) qualify with a draw; Croatia (3pts) must win or rely on best-third. High stakes both.",
    69: "Group K MD3: Colombia (6pts) qualified, Portugal (4pts, +5) near-safe; game is for top seeding so BOTH may rotate (Ronaldo rest risk).",
    70: "Group K MD3: DR Congo (1pt) need a win for a best-third chance; Uzbekistan (0pts, -7) effectively out.",
    71: "Group J MD3: straight shootout for 2nd, both on 3pts. Winner advances; a draw leaves both chasing best-third. High stakes.",
    72: "Group J MD3: Argentina (6pts, +5) qualified and top locked, expect heavy ROTATION (starters rested); Jordan (0pts) need a win plus favours.",
}
