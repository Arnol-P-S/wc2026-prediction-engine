"""A match prediction engine for the 2026 FIFA World Cup.

Elo ratings feed a Dixon-Coles corrected Poisson score grid, which is blended with
de-vigged bookmaker probabilities and then refitted so the scoreline distribution
stays coherent with the blended result. Picks maximise expected points under a
prediction game that pays 30 for an exact score, 10 for the right result, 10 for
naming any goalscorer, and 10 for calling how a knockout tie finished.

Start at `wc2026.model`, which is pure and holds the whole method.
"""

from __future__ import annotations

__version__ = "1.0.0"
__all__ = ["__version__"]
