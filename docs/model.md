# Model reference

Every parameter the engine uses, what it does, and why it is set where it is. The code
this describes is [`src/wc2026/model.py`](../src/wc2026/model.py), which is pure and holds
no tournament state.

## Scoring rules being optimised

The engine is not maximising accuracy in the abstract. It maximises points under a
specific prediction game:

| Award | Points | Condition |
| --- | --- | --- |
| Exact score | 30 | correct result *and* correct scoreline |
| Match result | 10 | correct home win, draw or away win |
| Goal scorer | 10 | any player from the actual scorers list, or "No Goal Scorers" on a 0-0 |
| Knockout finish | 10 | correct call of normal time, extra time or penalties |

An exact score pays 30 and a correct result pays 10, so being exact is worth 20 on top of
already being right about the result. That gives the objective function:

```
EV(scoreline s) = 20 * P(s) + 10 * P(result bucket of s)
```

In a knockout, the result and exact awards are judged on **who advances**, not the
90-minute scoreline. A 1-1 pick can still take the exact award if the named team wins the
shootout.

## Pipeline

### 1. Elo to goal rates

| Parameter | Value | Reasoning |
| --- | --- | --- |
| Elo divisor | 400 | the standard logistic |
| `HOST_ELO_BONUS` | 75 | applied when Mexico, USA or Canada play in their own country |
| `BASE_GOAL_TOTAL` | 2.45 | expected goals in an even match |
| `MISMATCH_GOAL_SLOPE` | 0.0016 | expected goals rise with the Elo gap, since a rout scores more |
| `MAX_GOAL_TOTAL` | 4.4 | cap, so a huge gap cannot run away |

Expected total goals is `min(2.45 + 0.0016 * |elo diff|, 4.4)`, split between the two
sides by win expectancy. A bookmaker over/under signal overrides the total outright,
through the per-match `TOTALS` map.

The Elo source is eloratings.net, which already accounts for margin of victory. That is
why no separate margin adjustment is applied on top.

### 2. Style tilts

Attack and defence multipliers per team, clamped to 0.8 to 1.25. A team's attack tilt
scales the goals it scores and its opponent's defence tilt scales what it concedes.

These are blended from two sources. The qualifying-only fit gives recent form in matches
that mattered. The verified 2021-2025 competitive record gives a longer baseline, taken
from `dataset/history.py`, normalised to the **confederation median** rather than the mean
so that one team hammering minnows cannot drag the scale. Each team's blend weight is
`min(1, matches_played / 25)`, cut to 0.45 where the record was flagged noisy.

Three special cases are handled explicitly, because dirty data on a single row can move a
prediction more than any tuning: Japan's inflated qualifying goal record is clamped,
Curacao and Canada are down-weighted, and New Zealand is forced neutral since Oceania
scorelines do not predict anything at this level.

With a market total already fixing expected goals, the tilts move only the split. Without
one, the total may drift by at most 15%.

`DEFENSE_ADJUST` raises a team's concession rate when a first-choice centre-back or keeper
was confirmed absent. Rough guide: a key centre-back out is about 1.08, two centre-backs
or a centre-back plus keeper about 1.15, a first-choice keeper about 1.10. The effect is
muted whenever a fresh market line is present, since the market has already priced the
absence at a blend weight of 0.70. It bites hardest on matches without a sharp line.

### 3. Score grid

Two independent Poissons over scorelines from 0-0 to 8-8, then the Dixon-Coles correction.

| Parameter | Value | Reasoning |
| --- | --- | --- |
| `MAX_GOALS` | 8 | beyond this the Poisson mass is negligible |
| `DC_RHO` | -0.15 | lifts 0-0 and 1-1, lowers 1-0 and 0-1 |

Independent Poissons systematically under-predict low-scoring draws. Dixon and Coles
(1997) fix this by reweighting exactly four cells. The published range for rho is roughly
-0.03 to -0.15 and this model sits at the strong end.

### 4. Market blend

Bookmaker 1X2 odds are de-vigged into probabilities and blended with the model.

| Parameter | Value | Reasoning |
| --- | --- | --- |
| `MARKET_WEIGHT_VERIFIED` | 0.70 | two independent books agreed after de-vigging |
| `MARKET_WEIGHT_EARLY` | 0.45 | single source, noisier and often stale |
| `SCORER_MARKET_WEIGHT` | 0.60 | anytime-goalscorer cards carry a much fatter margin, often 140% to 160% |

The blend then **refits the goal rates** to the blended result probabilities, by binary
search on the home/away goal share, rather than rescaling buckets of the existing grid.

This distinction is the single most important implementation detail in the repository.
Rescaling a result bucket multiplies every scoreline inside it by the same factor, which
leaves the scorelines untouched relative to each other. The grid stops agreeing with its
own buckets. In an early version that produced a match whose most likely scoreline pointed
at the opposite team from the bucket it belonged to. Refitting keeps the exact-score
distribution coherent with the blended result by construction.

### 5. Draw calibration

`DRAW_INFLATE` is 1.40, multiplying the draw diagonal `(k,k)` inside the grid before
renormalising.

An earlier version multiplied the draw *bucket* after the grid was built. That was wrong
in three ways. It broke coherence, since the grid no longer summed to one without a patch.
It was blind to which scorelines inside the bucket were plausible. And it was blind to how
strong the favourite was, so it could flip a favourite outright, which forced a hard 0.95
cap to paper over.

Inflating the diagonal is coherent and self-limiting. A heavy favourite carries little
draw mass, so its draws barely move, and no cap is needed.

The value was set so the mean draw probability across the 72 group fixtures lands between
the historical group-stage rate near 26% and the rate this tournament produced, then
frozen. It was deliberately **not** tuned to minimise the observed Brier score. On a
sample this size that would be fitting noise.

### 6. Choosing the pick

Group matches take the argmax of `20 * P(s) + 10 * P(result)` over the whole grid.

Knockout ties are different, because the awards follow who advances. Naming the favourite
maximises the result term, and since that term is then fixed, the scoreline choice reduces
to maximising the exact-score chance among scorelines where the favourite goes through.

Drawn scorelines are discounted by `DRAW_EXACT_DISCOUNT`, set to 0.25. A drawn pick only
takes the exact award if extra time stays goalless **and** the named shootout winner is
right. Both are close to coin-flips, so the joint chance is a quarter. An earlier version
used a half and systematically overrated 1-1 picks.

The finish-time call is kept coherent with the scoreline. A decisive pick pairs with
normal time, which is the highest-expected-value option on its own for any realistic draw
probability. A draw pick pairs with penalties, because the draw pick has already said the
tie goes past 90 minutes, and the two awards then land together.

## Goalscorer selection

Each team contributes a pool in priority order: the match lean or standing talisman, the
set-piece or aerial threat, the talisman, the backup, then the penalty taker and a scoring
midfielder. Role shares are `(0.33, 0.24, 0.18, 0.12, 0.07, 0.04, 0.02)`.

Those shares are scaled by `PLAYER_SCORING`, a multiplier from verified international
goals per game, centred near 1.0 and clamped to 0.45 to 1.6. The scaled shares are then
renormalised back to the pool's original total, which keeps the team's overall scoring
rate, and therefore the implied probability of 0-0, unchanged.

Both teams are guaranteed representation in the returned list. Taking each side's best few
rather than one global ranking keeps the underdog's penalty taker visible, which a global
top-N buries behind the favourite.

Where a de-vigged anytime-goalscorer line exists, it is blended in at 0.60. That line
prices the confirmed eleven, expected minutes, penalty duty and the individual matchup,
none of which a season-level scoring rate can see.

`LINEUP_OUT` and `SUSPENDED` remove players from a match. `LINEUP_IN` promotes a confirmed
surprise starter.

## What was deliberately left out

Each of these was considered and rejected. The sample is one tournament, and the model is
already close to the sharp market it is blending with.

- **Negative binomial or Conway-Maxwell-Poisson counts.** These fix over-dispersion in
  goal counts. At 104 matches the improvement is inside the noise, and both add a
  parameter that has to be fitted on the same small sample.
- **Bivariate Poisson.** Models the correlation between the two teams' scores directly.
  Dixon-Coles already captures the part of that correlation which matters, in the
  low-scoring cells, at a fraction of the complexity.
- **Machine-learned ratings.** Nothing to learn from that a 48-team tournament can support
  without overfitting, and the Elo source already encodes margin of victory.
- **Post-hoc probability calibration.** Fitting a calibration curve on 104 outcomes and
  then scoring against the same 104 outcomes measures nothing.

Deferred rather than rejected, if a much larger sample were available: Glicko-2 rating
deviation weighting, James-Stein shrinkage across teams, and Bayesian conjugate updating
within the tournament.

## References

- Dixon, M. and Coles, S. (1997). Modelling association football scores and inefficiencies
  in the football betting market. *Journal of the Royal Statistical Society: Series C*.
- Constantinou, A. and Fenton, N. (2012). Solving the problem of inadequate scoring rules
  for assessing probabilistic football forecast models. *Journal of Quantitative Analysis
  in Sports*.
