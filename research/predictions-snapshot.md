# WC2026: Engine Snapshot & Calibration Log (updated June 15, 2026)

## Score so far: 120 pts over 16 graded matches (7.5/match).
Brier 0.678 (better than 0.667 guessing). Points by match: M1 30, M2 10, M3 0, M4 20, M5 10, M6 10, M7 10, M8 0, M9 20, M10 0, M11 0, M12 10, M13 0, M14 0, M15 0, M16 0. Full grade in wc2026_calibration.csv.

## Where points were lost: DRAWS.
8 of 16 games drew; the engine scored 20 total from those 8 (and 0 from the 4 MD2 draws). Non-draws gave 100 from 8 games. Fix shipped: draw calibration + set-piece scorers (see match-analysis-xg.md, set-piece-takers.md).

## Engine version history
- v1: Elo + Poisson + Dixon-Coles + market blend.
- v2 (Jun 12): TOTALS overrides, tiered market weights, coherent lambda refit, MATCH_SCORER_LEAN.
- v3 (Jun 12): ATTACK/DEFENSE style tilts from qualifying GF/GA.
- v4 (Jun 13): mild draw calibration after 12 games; wc2026_refresh.py (live Elo) + wc2026_grade.py (points+Brier).
- v5 (Jun 15): draw recalibration to ~31% (rho -0.13, DRAW_LIFT 1.8) after 16 games hit 50% draws; SET_PIECE_THREAT layer (48 teams) folded into scorer_options; grader name-normalization fix.

## Known data caveats
- DRAW_LIFT 1.8 is regularized, NOT fit to the 50% sample; re-tune via wc2026_grade.py once n>=30.
- MARKET anchors for M25+ are single-source early lines; re-verify each matchday.
- Inferred set-piece threats (re-verify): Curacao, Ecuador, Uzbekistan, Panama, South Africa, Cape Verde.
- Scoring confirmed: exact score = 30 total (result 10 + score 20); result-only 10; scorer 10; perfect 40.
