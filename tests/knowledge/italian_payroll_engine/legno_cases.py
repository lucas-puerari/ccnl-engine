"""One month of a worker of the wood and furniture industry (legno, arredamento)."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING, Any

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

__all__ = ["LEGNO", "events_paid", "month"]

LEGNO = "legno-arredamento-federlegno"
#: A hire whose first seniority step starts after every month of the tests.
NEW = date(2026, 1, 1)


def month(
    level: str,
    when: tuple[int, int],
    *events: WorkEvent,
    hired: date = NEW,
    employer: EmployerProfile = EMPLOYER,
    second_level: bool | None = True,
    category: WorkerCategory | None = WorkerCategory.OPERAIO,
    employment: dict[str, Any] | None = None,
    opening: PeriodState | None = None,
    run: PayrollRun | None = None,
) -> PeriodResult:
    """Return the payslip of ``when`` (year, month) for a worker of ``level``.

    The firm has a second-level agreement unless ``second_level`` says
    otherwise, so the guarantee element of art. 39 stays out of the pay.
    ``run`` is another run paid in the month, the tredicesima of December.

    Returns:
        The engine result of the month.
    """
    year, number = when
    facts: dict[str, Any] = {
        "contract_type": Permanent(),
        "category": category,
        "seniority": SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        "roles": frozenset(),
        "tfr_treasury_fund": False,
        "pension_fund": NoPensionFund(),
        "fund_opt_ins": frozenset(),
        **(employment or {}),
    }
    return ENGINE.calculate_period(
        PeriodInput(
            run=run or PayrollRun.regular(year=year, month=number),
            payment_date=date(year, number, 27),
            employment=Employment(ccnl_id=LEGNO, level_code=level, **facts),
            employer=replace(employer, second_level_premium=second_level),
            facts=PeriodFacts(events=events),
            opening_state=opening or PeriodState.zero(),
        )
    )


def events_paid(result: PeriodResult) -> list[Decimal]:
    """Return the amounts the events of the month pay, in order.

    Returns:
        The amounts from the smallest.
    """
    return sorted(i.amount for i in result.pay_items if "_evt" in i.item_id)
