# Team 2021-2025 competitive history (verified)

Collected June 18, 2026 under a two-source integrity rule
(Wikipedia / Transfermarkt / FBref / national FAs / ESPN). Window: Jan 2021 to Jun 2026,
COMPETITIVE matches only (World Cup + qualifiers, continental finals + qualifiers, Nations
League, Gold Cup / Arab Cup / Asian Cup as applicable). Friendlies excluded. Shootouts
counted as draws (matches the project's shootout-as-draw scoring rule).

These numbers feed `wc2026_history.py` -> ATTACK_5YR / DEFENSE_5YR, blended into the engine's
ATTACK / DEFENSE weighted by TEAM_DATA_WEIGHT (sample size, cut for noisy rows). Raw GF/GA per
game is normalized to the confederation MEDIAN (robust to minnow-bashing), sqrt-damped, clamped
0.8-1.25. Nothing here overrides the retained qualifying tilt; it blends with it.

Confidence: VERIFIED = two sources agree. SUBSET = a clearly-bounded verified slice (some
competitions could only be single-sourced and were excluded, not guessed). noisy = down-weighted.

| Team | MP | GF | GA | GF/g | GA/g | Draw% | Confidence | noisy |
|------|----|----|----|------|------|-------|-----------|-------|
| Spain | 55 | 128 | 41 | 2.33 | 0.75 | 24% | VERIFIED | |
| France | 50 | 105 | 45 | 2.10 | 0.90 | 28% | VERIFIED | |
| England | 57 | 136 | 32 | 2.39 | 0.56 | 23% | VERIFIED | |
| Portugal | 56 | 135 | 46 | 2.41 | 0.82 | 16% | VERIFIED | |
| Germany | 44 | 111 | 43 | 2.52 | 0.98 | 23% | VERIFIED | |
| Netherlands | 55 | 135 | 58 | 2.45 | 1.05 | 24% | VERIFIED | |
| Norway | 32 | 73 | 32 | 2.28 | 1.00 | 19% | VERIFIED | |
| Croatia | 57 | 98 | 55 | 1.72 | 0.96 | 28% | VERIFIED | |
| Belgium | 20 | 53 | 13 | 2.65 | 0.65 | 35% | VERIFIED (subset) | |
| Switzerland | 45 | 74 | 58 | 1.64 | 1.29 | 27% | VERIFIED | |
| Austria | 15 | 29 | 11 | 1.93 | 0.69 | 13% | VERIFIED (San Marino 10-0 removed) | yes |
| Turkey | 47 | 99 | 68 | 2.11 | 1.45 | 19% | VERIFIED | |
| Scotland | 14 | 21 | 20 | 1.50 | 1.43 | 14% | SUBSET (WCQ + NL only) | yes |
| Sweden | 42 | 68 | 54 | 1.62 | 1.29 | 14% | VERIFIED | |
| Czechia | 45 | 67 | 55 | 1.49 | 1.22 | 24% | VERIFIED | |
| Bosnia | 41 | 50 | 67 | 1.22 | 1.63 | 29% | VERIFIED | |
| Argentina | 52 | 91 | 28 | 1.75 | 0.54 | 23% | VERIFIED | |
| Colombia | 49 | 68 | 47 | 1.39 | 0.96 | 39% | VERIFIED | |
| Brazil | 34 | 49 | 25 | 1.44 | 0.74 | 26% | VERIFIED | |
| Ecuador | 18 | 14 | 5 | 0.78 | 0.28 | 44% | SUBSET (WCQ only) | yes |
| Uruguay | 24 | 33 | 16 | 1.38 | 0.67 | 37% | VERIFIED (subset) | |
| Paraguay | 26 | 25 | 24 | 0.96 | 0.92 | 31% | VERIFIED (subset) | |
| Mexico | 32 | 43 | 17 | 1.34 | 0.53 | 22% | VERIFIED (subset) | |
| USA | 21 | 27 | 17 | 1.29 | 0.81 | 29% | SUBSET (Gold Cup/NL excluded) | |
| Canada | 9 | 10 | 7 | 1.11 | 0.78 | 33% | Copa America block (minnow blowouts excluded) | yes |
| Panama | 14 | 17 | 19 | 1.21 | 1.36 | 21% | VERIFIED (Octagonal) | |
| Haiti | 15 | 18 | 22 | 1.20 | 1.47 | 20% | SUBSET (Gold Cup + WCQ R3) | |
| Curacao | 10 | 27 | 5 | 2.75 | 0.55 | 30% | SUBSET (WCQ, minnow-inflated) | yes |
| Morocco | 39 | 74 | 21 | 1.90 | 0.54 | 18% | VERIFIED | |
| Senegal | 53 | 92 | 31 | 1.74 | 0.58 | 26% | VERIFIED | |
| Algeria | 47 | 104 | 38 | 2.21 | 0.81 | 23% | VERIFIED (CHAN excluded) | |
| Ivory Coast | 22 | 43 | 16 | 1.95 | 0.73 | 27% | SUBSET (AFCON23/25 + WCQ) | |
| Egypt | 21 | 31 | 11 | 1.48 | 0.52 | 20% | SUBSET (draw% shootout-inflated) | |
| Cape Verde | 15 | 24 | 11 | 1.60 | 0.73 | 27% | SUBSET (WCQ + AFCON23) | |
| Tunisia | 16 | 24 | 3 | 1.50 | 0.19 | 25% | SUBSET (GA vs weak opp) | yes |
| South Africa | 41 | 60 | 38 | 1.46 | 0.93 | 32% | SUBSET (forfeit-adjusted) | |
| Ghana | 41 | 59 | 40 | 1.44 | 0.98 | 34% | VERIFIED | |
| DR Congo | 16 | 21 | 11 | 1.31 | 0.69 | 38% | SUBSET (WCQ + AFCON23) | |
| Japan | 39 | 116 | 21 | 2.97 | 0.54 | 13% | VERIFIED (attack minnow-inflated, clamp absorbs) | |
| South Korea | 36 | 69 | 29 | 1.92 | 0.81 | 31% | VERIFIED | |
| Iran | 39 | 83 | 31 | 2.13 | 0.79 | 15% | VERIFIED | |
| Saudi Arabia | 19 | 20 | 15 | 1.05 | 0.79 | 37% | SUBSET (3rd-round GF/GA conflict) | |
| Iraq | 25 | 42 | 18 | 1.68 | 0.72 | 20% | SUBSET (3rd-round GF/GA conflict) | |
| Uzbekistan | 10 | 14 | 7 | 1.40 | 0.70 | 30% | VERIFIED (WCQ R3) | |
| Jordan | 26 | 48 | 20 | 1.85 | 0.77 | 27% | SUBSET (WCQ + Asian Cup 23) | |
| Qatar | 28 | 46 | 40 | 1.64 | 1.43 | 14% | SUBSET (ArabCup/AsianCup/WCQ) | |
| Australia | 41 | 80 | 27 | 1.95 | 0.66 | 22% | VERIFIED | |
| New Zealand | 10 | 44 | 2 | 4.40 | 0.20 | 0% | OFC minnows, NON-PREDICTIVE -> forced neutral | yes |

## Caveats baked into the model
- **Minnow inflation**: Japan (2.97 GF/g vs OFC/AFC minnows) is clamped at ATTACK 1.25; New Zealand (sole OFC, 4.40 GF/g) is forced to neutral 1.0/1.0 with weight 0.10; Curacao and Canada down-weighted (Canada uses the predictive Copa America block, not the 2021 11-0 type blowouts).
- **Subsets** are honest partial records: agents excluded any competition they could only single-source rather than guessing a full total. Sample weight already discounts small MP.
- **All club per-90 figures were unavailable** (FBref returned HTTP 403 to every agent); club form was used only as a secondary signal in player scoring, never as a verified rate.
- Sources: per-team Wikipedia "results (2020-present)" pages, the relevant WC2026 / continental qualifying group pages, and tournament pages, each cross-checked against Transfermarkt / ESPN / national-football-teams. Full URLs are in the June 18 agent reports; representative anchors are in data/sources.md.
