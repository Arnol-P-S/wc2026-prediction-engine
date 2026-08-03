# WC2026: Qualifying GF/GA and Style Tilts (fitted June 12, 2026)
Cross-validated by 6 independent agents (5 per-confederation + 1 all-48 sweep); every number agreed across both runs (only Mexico's friendly tally differed by 1, used 16/4).

Team | Conf | P | GF | GA | note
Mexico | CONCACAF | 10 | 16 | 4 | last-10 friendlies (host)
South Africa | CAF | 10 | 15 | 9 |
South Korea | AFC | 10 | 20 | 7 | third round
Czechia | UEFA | 8 | 18 | 8 | group only (playoff qualifier)
Canada | CONCACAF | 10 | 11 | 4 | last-10 friendlies (host)
Bosnia | UEFA | 8 | 17 | 7 | group only (playoff qualifier)
Qatar | AFC | 10 | 17 | 24 | third round
Switzerland | UEFA | 6 | 14 | 2 |
Brazil | CONMEBOL | 18 | 24 | 17 |
Morocco | CAF | 8 | 22 | 2 | Eritrea withdrew
Haiti | CONCACAF | 6 | 9 | 6 |
Scotland | UEFA | 6 | 13 | 7 |
USA | CONCACAF | 10 | 18 | 17 | last-10 friendlies (host)
Paraguay | CONMEBOL | 18 | 14 | 10 |
Australia | AFC | 10 | 16 | 7 |
Turkey | UEFA | 6 | 17 | 12 |
Germany | UEFA | 6 | 16 | 3 |
Curacao | CONCACAF | 6 | 13 | 3 |
Ivory Coast | CAF | 10 | 25 | 0 | [GA=0 UNVERIFIED, implausible, treat as estimate]
Ecuador | CONMEBOL | 18 | 14 | 5 |
Netherlands | UEFA | 8 | 27 | 4 |
Japan | AFC | 10 | 30 | 3 |
Sweden | UEFA | 6 | 4 | 12 | NL-route playoff qualifier
Tunisia | CAF | 10 | 22 | 0 | [GA=0 UNVERIFIED, implausible, treat as estimate]
Belgium | UEFA | 8 | 29 | 7 |
Egypt | CAF | 10 | 20 | 2 |
Iran | AFC | 10 | 19 | 8 |
New Zealand | OFC | 5 | 29 | 1 | vs minnows, no tilt fitted
Spain | UEFA | 6 | 21 | 2 |
Cape Verde | CAF | 10 | 16 | 8 |
Saudi Arabia | AFC | 10 | 7 | 8 |
Uruguay | CONMEBOL | 18 | 22 | 12 |
France | UEFA | 6 | 16 | 4 |
Senegal | CAF | 10 | 22 | 3 |
Iraq | AFC | 10 | 9 | 9 |
Norway | UEFA | 8 | 37 | 5 |
Argentina | CONMEBOL | 18 | 31 | 10 |
Algeria | CAF | 10 | 24 | 8 |
Austria | UEFA | 8 | 22 | 4 |
Jordan | AFC | 10 | 16 | 8 |
Portugal | UEFA | 6 | 20 | 7 |
DR Congo | CAF | 10 | 15 | 6 |
Uzbekistan | AFC | 10 | 14 | 7 |
Colombia | CONMEBOL | 18 | 28 | 18 |
England | UEFA | 8 | 22 | 0 | [GA=0 UNVERIFIED, implausible, treat as estimate]
Croatia | UEFA | 8 | 26 | 4 |
Ghana | CAF | 10 | 23 | 6 |
Panama | CONCACAF | 6 | 9 | 4 |

Tilt method (ATTACK/DEFENSE in wc2026_data.py): per-game GF and GA normalized by confederation mean, dampened by sqrt (Elo already encodes strength; tilts capture residual style), hosts' friendly numbers dampened by ^0.25, clamped to [0.80, 1.25]. DEFENSE > 1 = leaky. GA=0 floored at 0.05/game. New Zealand left neutral (no comparable opposition).

Sources: Wikipedia 2026 WC qualification pages per confederation (UEFA, CONMEBOL, AFC third round, CAF + group pages, CONCACAF third round, OFC) plus national-team results pages for hosts; full URLs in the agent reports of June 12.
