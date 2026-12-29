"""The average daily pay of INAIL and the twelfths of the extra months in it.

Art. 116 c. 2 D.P.R. 1124/1965: a sixth of the hourly earnings times the normal
weekly hours.  The claim of INAIL (Mod. 4 bis R.A., version of 12 January 2026,
p. 5) asks for the "tredicesima mensilità" and the "altre mensilità aggiuntive"
"per la determinazione della retribuzione media giornaliera", as a percentage
or an amount: each month of the CCNL beyond the twelve adds a twelfth.

A CCNL that says nothing of those twelfths has them set against the top-up with
the rest of the indemnity: it reaches the pay of the month, and the extra
months are paid whole.  Two clauses keep them apart, ``extra_months_withheld``
and ``whole_indemnity_kept``: the ratei of the indemnity post them.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import InjuryRates, InjuryRules
    from italian_payroll_engine.absence.insured.rules import MonthPay

__all__ = ["counted_daily", "daily_ratei", "monthly_daily", "ratei_apart"]

_ONE = Decimal(1)
_MONTHS = 12


def monthly_daily(
    pay: MonthPay, hourly_divisor: Decimal, weekly_hours: Decimal, rates: InjuryRates
) -> Decimal:
    """Return the average daily pay of INAIL on the monthly pay alone.

    Returns:
        A sixth of the hourly pay times the weekly hours.
    """
    return pay.monthly / hourly_divisor * weekly_hours / Decimal(rates.weekly_days)


def ratei_apart(rules: InjuryRules | None) -> bool:
    """Return whether ``rules`` keep the twelfths out of the comparison.

    Returns:
        ``True`` for a CCNL that withholds them or leaves the worker the whole
        indemnity (Autoscuole, Logistica), and for the operai of the edilizia,
        whose claim holds one overall increase ("maggiorazione omnicomprensiva
        in edilizia") in place of the extra months.
    """
    return rules is not None and (
        rules.extra_months_withheld
        or rules.whole_indemnity_kept
        or rules.hourly_integration is not None
    )


def daily_ratei(
    daily: Decimal, extra_months: int | Decimal, stated: Decimal | None
) -> Decimal:
    """Return the twelfths of the extra months in the average daily pay.

    Args:
        daily: The average daily pay on the monthly pay alone.
        extra_months: Months the CCNL pays beyond the twelve.
        stated: The amount of the claim, ``None`` when not stated.

    Returns:
        ``stated``, else a twelfth of ``daily`` for each extra month.
    """
    return daily * extra_months / _MONTHS if stated is None else stated


def counted_daily(
    rules: InjuryRules | None,
    daily: Decimal,
    extra_months: int | Decimal,
    stated: Decimal | None,
) -> Decimal:
    """Return the average daily pay the indemnity of the run is paid on.

    Returns:
        ``daily`` with its twelfths, or without them when :func:`ratei_apart`.
    """
    if ratei_apart(rules):
        return daily
    return daily + daily_ratei(daily, extra_months, stated)
