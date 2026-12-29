"""The rateos of the fractions of month summed over a window or a year."""

from __future__ import annotations

from decimal import Decimal

__all__ = ["cumulated_rateos"]

#: Days of a rateo and of the remainder that accrues one more, when the
#: fractions of month are cumulated.
_CUMULATED_MONTH_DAYS = 30
_CUMULATED_HALF = 15


def cumulated_rateos(days: int) -> Decimal:
    """Return the rateos the summed days of the partial months accrue.

    CCNL Pubblici Esercizi 8 February 2018 art. 183 c. 2: "un rateo mensile
    per ogni trenta giorni di calendario, nonché per la eventuale frazione
    residua pari o superiore a quindici giorni".

    Returns:
        One rateo for each 30 days and one for a remainder of 15 days or
        more.
    """
    whole, rest = divmod(days, _CUMULATED_MONTH_DAYS)
    return Decimal(whole + (1 if rest >= _CUMULATED_HALF else 0))
