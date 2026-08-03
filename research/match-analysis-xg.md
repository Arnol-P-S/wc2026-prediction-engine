# WC2026: Played-Match xG Analysis (M1-M16)

Gathered by 3 agents June 13-15, 2026 from Opta/theanalyst, ESPN, FotMob, Sofascore, xgscore.io, RealGM xG tracker. Purpose: tell whether the engine's prediction misses were model error (teams genuinely closer than rated) or variance (favorite dominated xG but dropped points). This drove the draw recalibration (rho -0.13, DRAW_LIFT 1.8).

Format: Match | score | xG (home-away) | scorers | verdict

- M1 Mexico 2-0 South Africa | xG not pulled | Quinones, Jimenez (header) | comfortable, 3 red cards
- M2 South Korea 2-1 Czechia | 1.84-0.81 | Hwang In-beom, Oh Hyeon-gyu; Krejci (long-throw header) | VARIANCE: SK doubled xG, deserved; Czech goal a low-xG set piece
- M3 Canada 1-1 Bosnia | 1.25-0.98 | Larin; Lukic (CB, corner header) | EVEN: slim gap, fair draw, Canada wasteful
- M4 USA 4-1 Paraguay | 1.35-0.47 | Balogun x2, Reyna, Bobadilla OG; Espinola | deserved but 4-1 flatters (own goal + stoppage worldie)
- M5 Qatar 1-1 Switzerland | 0.76-3.24 | Khoukhi (CB header 90+4); Embolo pen | VARIANCE: Switzerland 4.3x xG, ~26 shots, robbed late. Do NOT move closer
- M6 Brazil 1-1 Morocco | ~1.26-1.43 | Vinicius; Saibari | EVEN: Morocco edged xG, Brazil overrated
- M7 Haiti 0-1 Scotland | 1.06-1.05 | McGinn (deflected) | DEAD EVEN: Scotland won on deflection + 2nd-half luck (0.13 xG)
- M8 Australia 2-0 Turkey | 0.77-1.33 | Irankunda, Metcalfe | UPSET earned: Turkey 30 shots but low quality (1.33 xG), Australia clinical, keeper 8 saves
- M9 Germany 7-1 Curacao | 3.91-0.40 | Nmecha, Schlotterbeck (CB), Havertz x3, Musiala, Undav; Comenencia | total domination, deserved
- M10 Netherlands 2-2 Japan | 0.79-0.54 | van Dijk (CB header), Summerville; Nakamura, Kamada (deflection) | fairish draw, thin xG edge, late Japan luck
- M11 Ivory Coast 1-0 Ecuador | 1.52-1.01 | Amad Diallo 90' | UPSET but IC WON xG; Ecuador overrated, blunt (14 goals in 18 qualifiers)
- M12 Sweden 5-1 Tunisia | xG not pulled | Ayari, Isak, Gyokeres, Svanberg, Rekik | Tunisia collapse / Sweden clinical
- M13 Spain 0-0 Cape Verde | xG not pulled | No Goal Scorers | favorite held by low block, "No Goal Scorers" was the play
- M14 Belgium 1-1 Egypt | xG not pulled | Hany, Ashour (Egypt); Belgium via OG | Belgium attacking but held, draw
- M15 Saudi Arabia 1-1 Uruguay | low Saudi, high Uruguay | Al-Amri (CB, off Al-Dawsari corner); Maxi Araujo | Saudi low block + set-piece goal, Uruguay couldn't finish (28 shots)
- M16 Iran 2-2 New Zealand | xG not pulled | Rezaeian (DF), Mohebi (MF); NZ incl Eli Just | low-block sides trading set-piece/transition goals

## Headline lessons baked into the model
1. Draws hit 50% (8/16); favorites drop points even in mismatches -> draw lift to ~31%.
2. Goals come from set pieces by CBs/mids -> SET_PIECE_THREAT layer added (see set-piece-takers.md).
3. "No Goal Scorers" is a live scorer pick in low-block games (Spain 0-0).
4. The painful draws split: some genuine model error (Brazil, Scotland, Ecuador overrated), some pure variance (Switzerland dominated and drew). Do not overfit either way.
