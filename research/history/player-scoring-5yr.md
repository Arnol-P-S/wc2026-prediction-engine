# Player 2021-2025 scoring rates (verified)

Collected June 18, 2026 (same two-source pass as the team history). For each team's
key candidates (primary scorer, backup, set-piece threat, match leans) we recorded
international goals per game over the window (career rate where a clean window split was not
two-sourceable, flagged in the agent reports). This feeds `wc2026_history.py` -> PLAYER_SCORING,
a multiplier centered ~1.0 (intl g/g sqrt-damped vs a 0.30 baseline, clamped 0.45-1.6) that
reweights the scorer_options candidates toward proven scorers. Players not listed default to 1.0.

Club goals-per-90 were NOT verifiable (FBref HTTP 403 across all agents); club output was used
only as a soft secondary check, never as a recorded rate.

| Player | Team | Intl g/g | Note |
|--------|------|----------|------|
| Erling Haaland | Norway | 1.16 | elite (multiplier capped 1.6) |
| Harry Kane | England | 0.75 | |
| Cristiano Ronaldo | Portugal | 0.73 | caps EST |
| Deniz Undav | Germany | 0.70 | |
| Memphis Depay | Netherlands | 0.67 | |
| Frantzdy Pierrot | Haiti | 0.65 | career rate |
| Duckens Nazon | Haiti | 0.63 | single-source |
| Mehdi Taremi | Iran | 0.62 | |
| Viktor Gyokeres | Sweden | 0.62 | |
| Kylian Mbappe | France | 0.61 | |
| Sadio Mane | Senegal | 0.58 | |
| Lionel Messi | Argentina | 0.55 | |
| Son Heung-min | South Korea | 0.55 | |
| Jonathan David | Canada | 0.55 | |
| Patrik Schick | Czechia | 0.54 | |
| Brahim Diaz | Morocco | 0.52 | promoted above El Kaabi by rate |
| Eldor Shomurodov | Uzbekistan | 0.51 | |
| Mohamed Amoura | Algeria | 0.50 | |
| Marko Arnautovic | Austria | 0.49 | |
| Cyle Larin | Canada | 0.48 | aerial target |
| Raul Jimenez | Mexico | 0.47 | |
| Ayase Ueda | Japan | 0.47 | |
| Lautaro Martinez | Argentina | 0.46 | |
| Goncalo Ramos | Portugal | 0.45 | |
| Ayoub El Kaabi | Morocco | 0.44 | |
| Riyad Mahrez | Algeria | 0.44 | primary pen taker |
| Ali Olwan | Jordan | 0.44 | |
| Almoez Ali | Qatar | 0.43 | 0 goals in last 5 caps |
| Kevin De Bruyne | Belgium | 0.43 | primary BEL pen/delivery |
| Cody Gakpo | Netherlands | 0.42 | |
| Ferran Torres | Spain | 0.41 | |
| Kai Havertz | Germany | 0.41 | career |
| Luis Diaz | Colombia | 0.40 | |
| Breel Embolo | Switzerland | 0.40 | |
| Wilson Isidor | Haiti | 0.40 | |
| Chris Wood | New Zealand | 0.40 | |
| Folarin Balogun | USA | 0.39 | |
| Christian Pulisic | USA | 0.38 | |
| Edin Dzeko | Bosnia | 0.38 | |
| Nestory Irankunda | Australia | 0.375 | proven M8 scorer |
| Akram Afif | Qatar | 0.36 | |
| Nick Woltemade | Germany | 0.36 | |
| Alexander Sorloth | Norway | 0.36 | career |
| Aymen Hussein | Iraq | 0.35 | career |
| Amad Diallo | Ivory Coast | 0.35 | promoted to IC primary (Bonny unproven) |
| Darwin Nunez | Uruguay | 0.34 | |
| Lyle Foster | South Africa | 0.31 | |
| Andrej Kramaric | Croatia | 0.31 | career |
| Alexander Isak | Sweden | 0.31 | |
| Ollie Watkins | England | 0.30 | |
| Jordan Ayew | Ghana | 0.30 | |
| Mousa Al-Tamari | Jordan | 0.30 | |
| Michael Gregoritsch | Austria | 0.30 | |
| Igor Sergeev | Uzbekistan | 0.30 | |
| Cedric Bakambu | DR Congo | 0.30 | career; club-frozen flag |
| Ben Waine | New Zealand | 0.29 | |
| Oswin Appollis | South Africa | 0.29 | conflict 6-11 goals |
| Raphinha | Brazil | 0.28 | |
| Hwang Hee-chan | South Korea | 0.27 | |
| Antonio Sanabria | Paraguay | 0.27 | |
| Dailon Livramento | Cape Verde | 0.27 | conflict |
| Cecilio Waterman | Panama | 0.27 | |
| Che Adams | Scotland | 0.27 | |
| Julian Alvarez | Argentina | 0.27 | |
| Amirhossein Hosseinzadeh | Iran | 0.26 | recency-skewed |
| Thomas Partey | Ghana | 0.26 | career; visa-OUT for Canada venues only |
| Yoane Wissa | DR Congo | 0.25 | career |
| Salem Al-Dawsari | Saudi Arabia | 0.25 | |
| Hakan Calhanoglu | Turkey | 0.25 | conflict 11-16 |
| Ivan Perisic | Croatia | 0.25 | career |
| Nicolas Jackson | Senegal | 0.24 | not primary pen |
| Mohamed Salah | Egypt | 0.24 | window rate |
| Ali Al-Hamadi | Iraq | 0.25 | |
| Hazem Mastouri | Tunisia | 0.23 | |
| Tomas Soucek | Czechia | 0.23 | set-piece header |
| Harry Souttar | Australia | 0.226 | aerial CB |
| Franck Kessie | Ivory Coast | 0.22 | |
| Omar Marmoush | Egypt | 0.21 | conflict |
| Scott McTominay | Scotland | 0.21 | career; aerial |
| Vinicius Jr | Brazil | 0.20 | |
| Firas Al-Buraikan | Saudi Arabia | 0.20 | incomplete |
| Gervane Kastaneer | Curacao | 0.20 | window N/A |
| Takefusa Kubo | Japan | 0.18 | |
| Miguel Almiron | Paraguay | 0.159 | |
| James Rodriguez | Colombia | 0.15 | |
| Kenan Yildiz | Turkey | 0.17 | |
| Ramy Rabia | Egypt | 0.13 | low confidence |
| Ramy Bensebaini | Algeria | 0.13 | reliable pens |
| Merih Demiral | Turkey | 0.13 | aerial CB |
| Federico Valverde | Uruguay | 0.12 | primary URU pen |
| Ermedin Demirovic | Bosnia | 0.11 | |
| Adam Hlozek | Czechia | 0.10 | |
| Granit Xhaka | Switzerland | 0.10 | free-kicks |
| Ryan Mendes | Cape Verde | 0.10 | |
| Felix Torres | Ecuador | 0.10 | set-piece |
| Sebastian Tounekti | Tunisia | 0.09 | |
| Antoine Semenyo | Ghana | 0.09 | low intl rate despite club form |
| Yerry Mina | Colombia | 0.08 | aerial |
| Josko Gvardiol | Croatia | 0.08 | header |
| Cesar Montes | Mexico | 0.08 | aerial CB |
| Chris Richards | USA | 0.08 | aerial, scored 2025 GC final |
| Chancel Mbemba | DR Congo | 0.064 | header |
| Boualem Khoukhi | Qatar | 0.06 | strong header |
| Cristian Romero | Argentina | 0.06 | header |
| Gabriel Magalhaes | Brazil | 0.06 | header |
| Ko Itakura | Japan | 0.06 | CB aerial |
| Kevin Rodriguez | Ecuador | 0.06 | |
| Montassar Talbi | Tunisia | 0.06 | aerial inferred |
| Aymeric Laporte | Spain | 0.05 | header |
| Nayef Aguerd | Morocco | 0.05 | aerial |
| Manuel Akanji | Switzerland | 0.05 | conflict |
| Yazan Al-Arab | Jordan | 0.05 | aerial CB |
| Matheus Cunha | Brazil | 0.04 | |
| Nico Schlotterbeck | Germany | 0.04 | header |
| Mothobi Mvala | South Africa | 0.03 | header |
| Kalidou Koulibaly | Senegal | 0.03 | aerial CB |
| Gustavo Gomez | Paraguay | 0.024 | set-piece/pen contingent, 0 open-play |
| Kim Min-jae | South Korea | 0.02 | header |
| Ruben Dias | Portugal | 0.02 | |
| Abdulelah Al-Amri | Saudi Arabia | 0.02 | |
| William Saliba | France | 0.00 | header, 0 intl goals |
| Dan Burn | England | 0.00 | |
| Jose Maria Gimenez | Uruguay | 0.00 | aerial |
| Majid Hosseini | Iran | 0.00 | |
| Isak Hien | Sweden | 0.00 | |
| Abdukodir Khusanov | Uzbekistan | 0.00 | defensive aerial only |
| Ange-Yoan Bonny | Ivory Coast | 0.00 | debuted Jun 2026, 2 caps; demoted to backup |
| Roberto Lopes | Cape Verde | 0.00 | not a designated scorer |

## Players flagged but NOT relied on
- **Rangelo Janga (Curacao)**: prolific (career ~0.53 g/g) but OMITTED from the final 26-man WC2026 squad (two-sourced); removed as Curacao's set-piece threat.
- **Jovo Lukic (Bosnia)**: genuine international but a striker, not the CB the set-piece field implied; 0 in-window goals.
- Tahith Chong (Curacao) listed at 0.43 from a small sample (7 caps from Sep 2025); treat as low confidence.
