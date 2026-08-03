# WC2026: Set-Piece & Aerial Goal Threats (all 48 teams)
Gathered by 6 parallel agents June 15, 2026 (Transfermarkt, FBref, Sofascore, RotoWire, Opta, match reports). Reason: this tournament's goals skew heavily to set pieces scored by DEFENDERS/MIDFIELDERS, not strikers. Fed into SET_PIECE_THREAT in wc2026_data.py and the scorer_options() ranking.

Format: Team | open-play scorer | set-piece/aerial goal threat | backup
Mexico | scorer: Raul Jimenez | set-piece/aerial: Cesar Montes | backup: Santiago Gimenez
South Africa | scorer: Lyle Foster | set-piece/aerial: Mothobi Mvala | backup: Oswin Appollis
South Korea | scorer: Son Heung-min | set-piece/aerial: Kim Min-jae | backup: Hwang Hee-chan
Czechia | scorer: Patrik Schick | set-piece/aerial: Tomas Soucek | backup: Adam Hlozek
Canada | scorer: Jonathan David | set-piece/aerial: Cyle Larin | backup: Cyle Larin
Bosnia | scorer: Edin Dzeko | set-piece/aerial: Jovo Lukic | backup: Ermedin Demirovic
Qatar | scorer: Akram Afif | set-piece/aerial: Boualem Khoukhi | backup: Almoez Ali
Switzerland | scorer: Breel Embolo | set-piece/aerial: Manuel Akanji | backup: Granit Xhaka
Brazil | scorer: Raphinha | set-piece/aerial: Gabriel Magalhaes | backup: Matheus Cunha
Morocco | scorer: Ayoub El Kaabi | set-piece/aerial: Nayef Aguerd | backup: Brahim Diaz
Haiti | scorer: Duckens Nazon | set-piece/aerial: Frantzdy Pierrot | backup: Wilson Isidor
Scotland | scorer: Scott McTominay | set-piece/aerial: Scott McTominay | backup: Che Adams
USA | scorer: Folarin Balogun | set-piece/aerial: Chris Richards | backup: Christian Pulisic
Paraguay | scorer: Antonio Sanabria | set-piece/aerial: Gustavo Gomez | backup: Miguel Almiron
Australia | scorer: Mohamed Toure | set-piece/aerial: Harry Souttar | backup: Nestory Irankunda
Turkey | scorer: Kenan Yildiz | set-piece/aerial: Merih Demiral | backup: Hakan Calhanoglu
Germany | scorer: Nick Woltemade | set-piece/aerial: Nico Schlotterbeck | backup: Deniz Undav
Curacao | scorer: Gervane Kastaneer | set-piece/aerial: Rangelo Janga UNVERIFIED (squad inclusion unconfirmed, audit Jun 18) | backup: Tahith Chong
Ivory Coast | scorer: Ange-Yoan Bonny | set-piece/aerial: Franck Kessie | backup: Amad Diallo
Ecuador | scorer: Enner Valencia | set-piece/aerial: Felix Torres | backup: Kevin Rodriguez
Netherlands | scorer: Memphis Depay | set-piece/aerial: Virgil van Dijk | backup: Cody Gakpo
Japan | scorer: Ayase Ueda | set-piece/aerial: Ko Itakura | backup: Takefusa Kubo
Sweden | scorer: Viktor Gyokeres | set-piece/aerial: Isak Hien | backup: Alexander Isak
Tunisia | scorer: Hazem Mastouri | set-piece/aerial: Montassar Talbi | backup: Sebastian Tounekti
Belgium | scorer: Romelu Lukaku (fitness doubt, see scorers-injuries; safer picks: Belgium = De Ketelaere, Uruguay = Valverde) | set-piece/aerial: Romelu Lukaku | backup: Charles De Ketelaere
Egypt | scorer: Mohamed Salah | set-piece/aerial: Ramy Rabia | backup: Omar Marmoush
Iran | scorer: Mehdi Taremi | set-piece/aerial: Majid Hosseini | backup: Amirhossein Hosseinzadeh
New Zealand | scorer: Chris Wood | set-piece/aerial: Chris Wood | backup: Ben Waine
Spain | scorer: Mikel Oyarzabal | set-piece/aerial: Aymeric Laporte | backup: Ferran Torres
Cape Verde | scorer: Dailon Livramento | set-piece/aerial: Roberto Lopes | backup: Ryan Mendes
Saudi Arabia | scorer: Salem Al-Dawsari | set-piece/aerial: Abdulelah Al-Amri | backup: Firas Al-Buraikan
Uruguay | scorer: Darwin Nunez (fitness doubt, see scorers-injuries; safer picks: Belgium = De Ketelaere, Uruguay = Valverde) | set-piece/aerial: Jose Maria Gimenez | backup: Federico Valverde
France | scorer: Kylian Mbappe | set-piece/aerial: William Saliba | backup: Ousmane Dembele
Senegal | scorer: Sadio Mane | set-piece/aerial: Kalidou Koulibaly | backup: Nicolas Jackson
Iraq | scorer: Aymen Hussein | set-piece/aerial: Aymen Hussein | backup: Ali Al-Hamadi
Norway | scorer: Erling Haaland | set-piece/aerial: Alexander Sorloth | backup: Alexander Sorloth
Argentina | scorer: Julian Alvarez | set-piece/aerial: Cristian Romero | backup: Lionel Messi
Algeria | scorer: Mohamed Amoura | set-piece/aerial: Ramy Bensebaini | backup: Riyad Mahrez
Austria | scorer: Marko Arnautovic | set-piece/aerial: Michael Gregoritsch | backup: Michael Gregoritsch
Jordan | scorer: Ali Olwan | set-piece/aerial: Yazan Al-Arab | backup: Mousa Al-Tamari
Portugal | scorer: Cristiano Ronaldo | set-piece/aerial: Ruben Dias | backup: Goncalo Ramos
DR Congo | scorer: Cedric Bakambu | set-piece/aerial: Chancel Mbemba | backup: Yoane Wissa
Uzbekistan | scorer: Eldor Shomurodov | set-piece/aerial: Abdukodir Khusanov | backup: Igor Sergeev
Colombia | scorer: Luis Diaz | set-piece/aerial: Yerry Mina | backup: James Rodriguez
England | scorer: Harry Kane | set-piece/aerial: Dan Burn | backup: Ollie Watkins
Croatia | scorer: Andrej Kramaric | set-piece/aerial: Josko Gvardiol | backup: Ivan Perisic
Ghana | scorer: Antoine Semenyo | set-piece/aerial: Thomas Partey | backup: Jordan Ayew
Panama | scorer: Jose Fajardo | set-piece/aerial: Cecilio Waterman | backup: Cecilio Waterman

## Confirmed defender/CB set-piece scorers THIS tournament (validate the thesis)
Krejci (Czechia), van Dijk (Netherlands), Khoukhi (Qatar CB), Lukic (Bosnia CB), Schlotterbeck (Germany CB), Ramy Rabia (Egypt CB, AFCON), Majid Hosseini (Iran CB, x2), Abdulelah Al-Amri (Saudi CB, vs Uruguay), Mexico's Jimenez header opener.

## Roster corrections folded in (June 2026)
- Morocco: En-Nesyri CUT (May 26) -> aerial threat is Aguerd.
- Ghana: Salisu OUT (ACL) -> set-piece threat shifts to Thomas Partey.
- Croatia: penalty taker is Kramaric (in-play first choice), not Modric.
- Spain: Le Normand AND Huijsen both left out -> in-squad aerial CB is Laporte.
- Sweden: usual deliverers Forsberg + Kulusevski both injured out -> Ayari delivers.
- Japan: Mitoma + Minamino OUT; Ueda is penalty taker and aerial focal point.
- Jordan: Al-Naimat OUT (ACL) -> Olwan/Al-Arab carry the aerial threat.

## Inferred (lower confidence, re-verify): Curacao (Janga), Ecuador (Felix Torres), Uzbekistan (Khusanov), Panama (Waterman), South Africa (Mvala), Cape Verde (Lopes).

## Jun 23 sweep, verified set-piece scorers (now corrected in engine SET_PIECE_THREAT)
A two-source sweep replaced misattributed set-piece threats with the players actually scoring from set plays this tournament:
- Czechia: Ladislav Krejci (captain CB, pen + set-piece taker, scored M2), replaced Soucek (a midfielder)
- Iran: Ramin Rezaeian (set-piece full-back, scored M16), replaced Majid Hosseini
- New Zealand: Finn Surman (CB, scored M40), replaced Chris Wood (a striker)
- Cape Verde: Kevin Pina (scored M39 from a set play), replaced Roberto Lopes
- Norway: Leo Ostigard (CB, scored M18), replaced Sorloth (a striker)
- Tunisia: Omar Rekik (CB, scored Tunisia's only WC goal), replaced Talbi
