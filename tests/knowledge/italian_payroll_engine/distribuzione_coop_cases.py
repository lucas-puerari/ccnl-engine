"""Full payroll runs for the distribuzione cooperativa text cases.

Level 4 in March 2026: paga base 1,236.43, contingenza 524.49, terzo elemento
3.10: 1,764.02 a month, 10.6910 an hour (1/165), 10.5001 at 40 hours (1/168),
67.8469 a day (1/26).  The worker states 38 hours; ``full_time_weekly_hours``
``None`` leaves the week to the agreement.
"""

from __future__ import annotations

import re
from datetime import date
from decimal import Decimal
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
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    PeriodState,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

CCNL = "distribuzione-cooperativa-ancc"

#: The name of the run inside the id of a pay item.
_RUN = re.compile(r"_?\d{4}-\d{2}-[a-z]+")


def run(
    month: int = 3,
    *events: WorkEvent,
    level: str = "4",
    year: int = 2026,
    hired: date = date(2020, 1, 1),
    payroll: PayrollRun | None = None,
    employment: dict[str, Any] | None = None,
    employer: dict[str, Any] | None = None,
    facts: dict[str, Any] | None = None,
    prior_year: PriorYearTaxFacts | None = None,
    opening: PeriodState | None = None,
) -> PeriodResult:
    """Calculate a run of a full-time worker without seniority steps.

    ``employment``, ``employer`` and ``facts`` replace or add facts of theirs;
    ``payroll`` takes the place of the regular run of the month.

    Returns:
        The payroll result for the month and its events.
    """
    worker: dict[str, Any] = {
        "ccnl_id": CCNL,
        "level_code": level,
        "category": WorkerCategory.QUADRO if level == "Q" else WorkerCategory.IMPIEGATO,
        "contract_type": Permanent(),
        "employment_period": EmploymentPeriod(hired),
        "full_time_weekly_hours": WeeklyHours(Decimal(38)),
        "seniority": new_hire(year),
        "roles": frozenset(),
        "pension_fund": NoPensionFund(),
        "tfr_fund": no_tfr_fund(year),
        "tfr_treasury_fund": False,
    }
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=payroll or PayrollRun.regular(year, month),
            payment_date=date(year, month, 27),
            employment=Employment(**{**worker, **(employment or {})}),
            employer=EmployerProfile(**{
                "headcount": Headcount(50),
                **(employer or {}),
            }),
            facts=PeriodFacts(events=events, **(facts or {})),
            prior_year=prior_year or PriorYearTaxFacts(),
            opening_state=opening or PeriodState.zero(),
        )
    )


def items(result: PeriodResult, part: str) -> dict[str, Decimal]:
    """Return the pay items whose id holds ``part``.

    Returns:
        The amounts by the item id without the name of the run.
    """
    return {
        _RUN.sub("", i.item_id).strip("_"): i.amount
        for i in result.pay_items
        if part in i.item_id
    }


def amount(result: PeriodResult, suffix: str) -> Decimal:
    """Return the amount of the one pay item whose id ends with ``suffix``.

    Returns:
        The amount of the item.
    """
    (item,) = [i for i in result.pay_items if i.item_id.endswith(suffix)]
    return item.amount
