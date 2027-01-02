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

from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = [
    "extra_months_unpaid",
    "hourly_month",
    "in_tfr",
    "indemnity_allowances",
    "lodging_in_kind",
    "outside_tfr",
]

_MONTHS = Decimal(12)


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


def lodging_in_kind(chain: MonthlyPayChain) -> Decimal:
    """Return the monthly value of the service lodging ``chain`` gives in kind.

    The notice of the porters is "calcolata secondo il disposto dell'art. 2121
    cod. civ." (Portieri art. 132 c. 3), whose c. 3 counts the lodging.
    READING: at the values the CCNL prints for the TFR, the only ones it has.

    Returns:
        The lodging, its energy and its heating; zero without a lodging.
    """
    kept = (v for a, v in chain.allowances if a.in_kind and a.lodging is not None)
    return sum(kept, Decimal(0))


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


def outside_tfr(chain: MonthlyPayChain, payments: Decimal = _MONTHS) -> Decimal:
    """Return the individual elements of ``chain`` the TFR leaves out.

    Args:
        chain: The pay chain of the worker's month.
        payments: Monthly payments of a year the indemnity holds the ratei of.

    Returns:
        A month of the elements with ``tfr_relevant`` false, as the one of an
        omitted fund ("escluso il TFR"), with their part of the extra months.
    """
    return sum(
        (
            v * min(Decimal(a.months_per_year or payments), payments) / _MONTHS
            for a, v in chain.allowances
            if a.individual and not a.tfr_relevant and _read(a)
        ),
        Decimal(0),
    )


def in_tfr(amount: Decimal, monthly: Decimal, outside: Decimal) -> Decimal:
    """Return the part of an indemnity that enters the TFR base.

    Returns:
        ``amount`` less the share of the elements ``outside`` the TFR in the
        ``monthly`` pay it is measured on.
    """
    return amount - money(amount * outside / monthly) if outside else amount


def extra_months_unpaid(chain: MonthlyPayChain, payments: Decimal) -> Decimal:
    """Return the pay of ``chain`` the extra months of a year leave out.

    Args:
        chain: The pay chain of the worker's month.
        payments: Monthly payments of a year of the CCNL (13.5: half a 14th).

    Returns:
        For each element of the indemnity base, its month times the payments
        of the year that do not pay it: those beyond the allowance's own
        ``months_per_year``, and the extra months the seniority does not
        enter; less what a quattordicesima of more hours than a month adds,
        so below zero for it.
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
    return sum(unpaid, sum(seniority, -chain.fourteenth_beyond_month()))
