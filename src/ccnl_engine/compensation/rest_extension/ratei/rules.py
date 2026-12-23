"""The days a rest extension adds, which count for the ratei alone.

Turismo art. 114 bis c. 5 (renewal of 18 January 2014, pp. 15-16): with the
individual contract's consent the term is moved by the compensatory rest,
and "si terrà conto della maggiore durata del rapporto ai soli fini del
calcolo dei ratei di ferie, tredicesima e quattordicesima mensilità, con
esclusione del trattamento di fine rapporto e di ogni altro istituto di
legge e contrattuale".  The days after ``FixedTerm.term_ends_on`` up to the
last day are the extension: they accrue the ferie, the 13th and the 14th by
26ths (art. 161 and art. 225), not the permits of art. 111 nor the TFR.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.rest_extension.rules import extended
from ccnl_engine.employment.fixed_term.inputs import FixedTerm
from ccnl_engine.leave.accrual.rules import month_service

if TYPE_CHECKING:
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.leave.accrual.models import MonthService

__all__ = [
    "extension_credit",
    "extension_days",
    "extension_term",
    "month_working",
    "permit_service",
]

_TWENTY_SIX = Decimal(26)
_ONE = Decimal(1)


def extension_term(
    ccnl: CCNL, contract: object, period: EmploymentPeriod | None
) -> date | None:
    """Return the agreed term of a contract extended for the ratei alone.

    Returns:
        ``FixedTerm.term_ends_on`` when the CCNL carries the clause and the
        fixed term ends past it; ``None`` otherwise.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    clause = None if supplements is None else supplements.rest_extension_ratei_only
    if (
        clause is None
        or not isinstance(contract, FixedTerm)
        or not extended(contract, period)
    ):
        return None
    return contract.term_ends_on


def extension_days(term: date, period: EmploymentPeriod) -> frozenset[date]:
    """Return the days from the one after the term to the last day.

    Returns:
        Every calendar day of the extension.
    """
    ended = period.ended_on or term
    return frozenset(
        term + timedelta(days=i) for i in range(1, (ended - term).days + 1)
    )


def month_working(
    year: int, month: int, term: date, period: EmploymentPeriod
) -> tuple[int, int]:
    """Return the working days of a month served, and those up to the term.

    Returns:
        The days from Monday to Saturday the employment covers in the
        month, with the extension and without it.
    """
    at_term = replace(period, ended_on=term)
    full = month_service(year, month, period, frozenset(), known=True)
    to_term = month_service(year, month, at_term, frozenset(), known=True)
    return full.working, to_term.working


def extension_credit(term: date, period: EmploymentPeriod) -> Decimal:
    """Return the months of ratei the extension adds, in 26ths.

    Each month counts its working days over 26, a whole month at most
    (art. 161): the extension adds the credit of the months with it over
    the credit of the same months to the term.

    Returns:
        The added months, a fraction.
    """
    ended = period.ended_on or term
    total = Decimal(0)
    year, month = term.year, term.month
    while (year, month) <= (ended.year, ended.month):
        full, to_term = month_working(year, month, term, period)
        total += min(_ONE, full / _TWENTY_SIX) - min(_ONE, to_term / _TWENTY_SIX)
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return total


def permit_service(
    ccnl: CCNL,
    contract: object,
    period: EmploymentPeriod | None,
    month: date,
    suspended: frozenset[date],
    *,
    known: bool,
) -> MonthService | None:
    """Return the days of the month served toward the permits of art. 111.

    Returns:
        ``None`` unless the contract is extended for the ratei alone; else
        the service of the month with the days of the extension suspended.
    """
    term = extension_term(ccnl, contract, period)
    if term is None or period is None:
        return None
    off = suspended | extension_days(term, period)
    return month_service(month.year, month.month, period, off, known=known)
