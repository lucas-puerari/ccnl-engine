"""Full payroll runs for the Turismo Federalberghi text cases.

The level four of the two files in 2026: 1,660.69 and, from May, 1,695.69 in
the main one; 1,653.98 and 1,688.98 in the small hotels (art. 152 cc. 1-2 of
the renewal of 5 July 2024, PDF pp. 42-43).
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    Weekday,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.events import WorkEvent

MAIN = "turismo-federalberghi"
SMALL = "turismo-federalberghi-alberghi-minori"


def run(
    kind: str,
    month: int,
    *,
    hired: date = date(2025, 1, 1),
    events: tuple[WorkEvent, ...] = (),
    ended: date | None = None,
    weekly_rest_day: Weekday = Weekday.SUNDAY,
    ccnl: str = MAIN,
    period: EmploymentPeriod | None = None,
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
    facts: dict[str, Any] | None = None,
) -> PeriodResult:
    """Calculate an actual level-four, full-time 2026 payroll run.

    ``employment`` and ``employer`` replace or add facts of the two, ``facts``
    those of the month.

    Returns:
        The payroll result for the specified period and events.
    """
    worker: dict[str, Any] = {
        "ccnl_id": ccnl,
        "level_code": "4",
        "contract_type": Permanent(),
        "employment_period": period
        or EmploymentPeriod(
            hired,
            ended,
            TerminationCause.DISMISSAL if ended else None,
            just_cause=False if ended else None,
        ),
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        "pension_fund": NoPensionFund(),
        "tfr_treasury_fund": False,
        "weekly_rest_day": weekly_rest_day,
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=getattr(PayrollRun, kind)(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(**{**worker, **(employment or {})}),
            employer=EmployerProfile(**{
                "headcount": Headcount(20),
                **(employer or {}),
            }),
            facts=PeriodFacts(events=events, **(facts or {})),
            opening_state=opening or PeriodState.zero(),
        )
    )


def amount(result: PeriodResult, suffix: str) -> Decimal:
    """Return the amount of the one pay item whose id ends with ``suffix``.

    Returns:
        The amount of the item.
    """
    (item,) = [i for i in result.pay_items if i.item_id.endswith(suffix)]
    return item.amount
