"""Terms of a month of 2,600.00, 100.00 a day at a twenty-sixth."""

from __future__ import annotations

import calendar
from datetime import date
from decimal import Decimal

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.paid.models import AbsenceReason, PaidShare
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

CHAIN = MonthlyPayChain(Decimal(2600), Decimal(0), ())
_CCNL = load_ccnl("commercio-confcommercio")


def month_terms(
    method: DailyDivisorMethod = DailyDivisorMethod.BY_26,
    *,
    month: int = 7,
    share: str | None = None,
    **rules: object,
) -> HourlyTerms:
    """Return the terms of a month of 2026 under ``method``.

    Args:
        method: Daily divisor method of the CCNL.
        month: Month of 2026.
        share: Share the employer pays of an absence for a ``visit``.
        **rules: Other fields of the absence rule.

    Returns:
        Terms without the clause of one quota a day (``AbsenceRules``).
    """
    work = _CCNL.work_rules
    assert work is not None
    assert work.absence_rules is not None
    source = work.absence_rules.provenance
    assert source is not None
    reasons: tuple[AbsenceReason, ...] = ()
    if share is not None:
        paid = PaidShare(valid_from=date(2026, 1, 1), share=Decimal(share))
        reasons = (AbsenceReason(reason="visit", shares=(paid,), provenance=source),)
    absence = work.absence_rules.model_copy(
        update={
            "daily_divisor_method": method,
            "quota_per_absent_day": False,
            "daily_hours": Decimal(8),
            "reasons": reasons,
            **rules,
        }
    )
    ccnl = _CCNL.model_copy(
        update={"work_rules": work.model_copy(update={"absence_rules": absence})}
    )
    last = calendar.monthrange(2026, month)[1]
    return HourlyTerms(
        ccnl=ccnl,
        chain=CHAIN,
        pay_chain=CHAIN,
        month_chain=CHAIN,
        ruleset="ccnl/x",
        employed=(date(2026, month, 1), date(2026, month, last)),
    )


def days_off(
    first: int,
    last: int,
    days: int | None,
    *,
    month: int = 7,
    unpaid: bool = False,
    reason: str | None = None,
) -> AbsenceEvent:
    """Return an absence of ``days`` of eight hours in 2026.

    Returns:
        The event, without the caller's rate.
    """
    return AbsenceEvent(
        date(2026, month, first),
        Decimal(8 * (days or 1)),
        end_date=date(2026, month, last),
        working_days=days,
        no_pay_due=unpaid,
        reason=reason,
    )
