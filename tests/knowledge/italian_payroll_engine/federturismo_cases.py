"""Full payroll runs for the Industria turistica text cases.

Level C2 in the general table: 1,671.59 from June 2025, 1,706.59 from May 2026
and 1,756.59 from April 2027 (circular of 16 January 2025, p. 1).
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
    PriorYearTaxFacts,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    Weekday,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.events import WorkEvent

CCNL = "industria-turistica-federturismo"


def run(
    month: int,
    subsector: str | None = "strutture_alberghiere",
    *,
    year: int = 2026,
    hired: date = date(2025, 1, 1),
    events: tuple[WorkEvent, ...] = (),
    ended: date | None = None,
    weekly_rest_day: Weekday = Weekday.SUNDAY,
    period: EmploymentPeriod | None = None,
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
    payroll: PayrollRun | None = None,
    facts: dict[str, Any] | None = None,
    prior_year: PriorYearTaxFacts | None = None,
) -> PeriodResult:
    """Calculate a full-time C2 payroll run of a firm of ``subsector``.

    ``employment``, ``employer`` and ``facts`` replace or add facts of theirs;
    ``payroll`` takes the place of the regular run of the month.

    Returns:
        The payroll result for the specified period and events.
    """
    worker: dict[str, Any] = {
        "ccnl_id": CCNL,
        "level_code": "C2",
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
        "roles": frozenset(),
        "weekly_rest_day": weekly_rest_day,
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=payroll or PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(**{**worker, **(employment or {})}),
            employer=EmployerProfile(**{
                "headcount": Headcount(20),
                "subsector": subsector,
                **(employer or {}),
            }),
            facts=PeriodFacts(events=events, **(facts or {})),
            prior_year=prior_year or PriorYearTaxFacts(),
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


def items(result: PeriodResult, part: str) -> dict[str, Decimal]:
    """Return the pay items whose id holds ``part``, by id.

    Returns:
        The amounts by item id.
    """
    return {i.item_id: i.amount for i in result.pay_items if part in i.item_id}
