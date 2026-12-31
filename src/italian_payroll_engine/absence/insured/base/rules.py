"""The INPS base of a maternity or paternity leave, and what its absence means.

Both leaves are paid on the pay of the month before the leave (art. 23
D.Lgs. 151/2001, which art. 29 applies to the paternity leave).  When the
engine can compute that base and the leave does not state it, the fact is
missing; when it cannot (an operaia, a month not worked in full), the run
keeps the pay of its own month and records a non-blocking notice.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.maternity.base.rules import (
    maternity_daily_base,
    ratei_share,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.inputs import MaternityLeaveEvent
    from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

__all__ = [
    "LeaveBase",
    "leave_base",
    "payments_before",
    "run_daily_base",
    "withheld_share",
]

_MONTHS = 12


@dataclass(frozen=True)
class LeaveBase:
    """The daily base of a leave and what the run reports about it.

    Attributes:
        rmgg: The daily base, ``None`` when the run takes its own pay.
        issues: The missing-fact issue or the notice explaining the fallback.
    """

    rmgg: Decimal | None
    issues: tuple[CalculationIssue, ...] = ()


def payments_before(terms: InsuredTerms, started_on: date) -> Decimal | None:
    """Return the monthly payments of the CCNL in the month before the leave.

    Returns:
        The payments on the last day of that month, ``None`` when unknown.
    """
    series = terms.monthly_payments
    month_before = started_on.replace(day=1) - timedelta(days=1)
    period = None if series is None else series.period_at(month_before)
    return None if period is None else period.value


def leave_base(
    base: InpsSicknessBase | None,
    terms: InsuredTerms,
    started_on: date,
    *,
    capability: str,
    field: str,
    code: str,
) -> LeaveBase:
    """Return the daily base of a leave and the issue or notice it raises.

    Args:
        base: The pay of the month before, as the leave states it.
        terms: The terms of the run.
        started_on: First day of the leave.
        capability: Capability of the leave.
        field: Public field the leave states the base in.
        code: Code of the missing-fact issue.

    Returns:
        The base; an issue when it is computable but not stated, the
        notice when the engine cannot compute it; zero, so that the run
        posts no indemnity, when INPS pays the worker directly.
    """
    if terms.inps_direct:
        return LeaveBase(Decimal(0))
    rmgg, computable = maternity_daily_base(
        base, terms.category, payments_before(terms, started_on)
    )
    if rmgg is not None:
        return LeaveBase(rmgg)
    if not computable:
        notice = CalculationIssue(
            code=f"{capability}_run_pay_fallback",
            message=(
                f"The prior month's INPS base for this leave ({field}) could not "
                "be determined. The indemnity uses this run's pay instead."
            ),
            status=CalculationStatus.FINAL,
            capability=capability,
            cause=IssueCause.CONDITION,
            blocks=False,
        )
        return LeaveBase(None, issues=(notice,))
    issue = CalculationIssue(
        code=code,
        message=(
            "INPS pays the indemnity on the pay of the month before the leave "
            f"({field}), which the leave does not state; the indemnity is "
            "computed on the pay of the run meanwhile"
        ),
        status=CalculationStatus.PROVISIONAL,
        capability=capability,
        fact=field.rsplit(".", 1)[-1],
    )
    return LeaveBase(None, issues=(issue,))


def withheld_share(
    rules: MaternityRules | None,
    terms: InsuredTerms,
    event: MaternityLeaveEvent,
    rmgg: Decimal | None,
) -> Decimal:
    """Return the share of the INPS indemnity left out of the top-up.

    Returns:
        That of the ratei of the extra months, when they are withheld with
        those months or paid only in part for the leave (``extra_month_share``),
        INPS paying the rest; zero for a CCNL without either clause or an
        unknown number of extra months.
    """
    payments = payments_before(terms, event.started_on)
    if rules is None or payments is None:
        return Decimal(0)
    if not rules.extra_months_withheld and rules.extra_month_share is None:
        return Decimal(0)
    extra = max(payments - _MONTHS, Decimal(0))
    return ratei_share(event.maternity_base_pay, terms.category, extra, rmgg)


def run_daily_base(pay: MonthPay, divisor: int) -> Decimal:
    """Return the daily base on the pay of the run, with the extra months.

    Returns:
        The monthly pay over ``divisor`` plus its daily rateo of the extra
        months, unrounded.
    """
    monthly, days = pay.monthly, Decimal(divisor)
    return monthly / days + monthly * pay.extra_months / (_MONTHS * days)
