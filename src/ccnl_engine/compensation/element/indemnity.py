"""The monthly pay the termination indemnities are measured on.

The indemnity of the leave left at the termination (D.Lgs. 66/2003 art. 10
c. 2) and the notice indemnity (art. 2118 c.c., on the pay of art. 2121)
read the monthly pay of the chain: its base, seniority and the cash
allowances, with the value of a benefit in kind the CCNL counts in the
"retribuzione globale di fatto" (``Allowance.in_global_pay``; art. 2121 c. 3
c.c.: "Fa parte della retribuzione anche l'equivalente del vitto e
dell'alloggio dovuto al prestatore di lavoro"), but an allowance whose
CCNL already includes its incidence on every institute
(``Allowance.indemnity_relevant`` false: Autoferrotranvieri EDR 2024,
"comprensivo dell'incidenza su tutti gli istituti diretti,
indiretti e differiti di legge e di contratto").

The notice indemnity adds the ratei of the extra months: only those that pay
the element.  An element paid twelve times a year, or an EDR paid in the
13th and not in the 14th, has no rateo of the months it is left out of.

An element paid by the hour (the indennità territoriale di settore, mensa and
trasporto of the edilizia tables) has no monthly amount in the chain: the notice
of a CCNL that names it (``NoticeRules.hourly_elements``) counts its rate
(:func:`hourly_month`).
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from ccnl_engine.compensation.allowance.models import Allowance
    from ccnl_engine.compensation.element.types import MonthlyPayChain

__all__ = ["extra_months_unpaid", "hourly_month", "indemnity_allowances"]


def indemnity_allowances(chain: MonthlyPayChain) -> Decimal:
    """Return the allowances of ``chain`` the termination indemnities read.

    Returns:
        The rounded sum of the cash allowances and of the benefits in kind
        ``in_global_pay``, less those not ``indemnity_relevant``.
    """
    return money(sum((v for a, v in chain.allowances if _read(a)), Decimal(0)))


def _read(allowance: Allowance) -> bool:
    return allowance.indemnity_relevant and (
        not allowance.in_kind or allowance.in_global_pay
    )


def hourly_month(chain: MonthlyPayChain, day: date, hours: Decimal) -> Decimal:
    """Return the month of the elements ``chain`` pays by the hour.

    Returns:
        Their rates on ``day`` times ``hours``, the hours of a month, less the
        elements out of every institute (``tfr_relevant`` false: the EVR).
    """
    rates = (
        a.hourly.value_at(day)
        for a, _ in chain.allowances
        if a.hourly is not None and a.tfr_relevant and _read(a)
    )
    return money(sum(rates, Decimal(0)) * hours)


def extra_months_unpaid(chain: MonthlyPayChain, payments: Decimal) -> Decimal:
    """Return the pay of ``chain`` the extra months of a year leave out.

    Args:
        chain: The pay chain of the worker's month.
        payments: Monthly payments of a year of the CCNL (13.5: half a 14th).

    Returns:
        For each element of the indemnity base, its month times the payments
        of the year that do not pay it: those beyond the allowance's own
        ``months_per_year``, and the extra months the seniority does not
        enter.
    """
    unpaid = (
        v * (payments - min(Decimal(a.months_per_year), payments))
        for a, v in chain.allowances
        if a.months_per_year is not None and _read(a)
    )
    seniority = (
        chain.seniority * min(max(payments - (month - 1), Decimal(0)), Decimal(1))
        for month in chain.seniority_excluded_from
    )
    return sum(unpaid, sum(seniority, Decimal(0)))
