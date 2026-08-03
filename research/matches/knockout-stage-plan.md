# Knockout Stage Research Plan (M73-M104, 32 matches)

Knockout pairings do not exist until the group stage settles (group games end June 27, 2026; Round of 32 starts June 28). Per-match research files (m073-*.md to m104-*.md) will be created the same way as the group files ONCE each matchup is confirmed.

Counts: 16 Round of 32 + 8 Round of 16 + 4 quarterfinals + 2 semifinals + 1 third-place match + 1 final = 32.

Bracket structure (who feeds where) lives in `data/schedule-results.md`. The engine's PROVISIONAL knockout projections (based on projected group finishes) are in the Knockout Bracket sheet of `wc2026_predictions.xlsx`.

Workflow when a knockout matchup confirms:
1. Web search odds/team news for the confirmed pairing (include month + year in queries).
2. Write `data/matches/m0NN-<home>-vs-<away>.md` with the same sections as group files.
3. Add the market anchor to `MARKET` in `wc2026_data.py`, rerun predictor + excel.
4. Knockout exact-score picks MUST include the shootout winner when predicting a draw.
