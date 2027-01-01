"""What a run says of the tasks."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.inputs import IndividualElement, NoPensionFund, Permanent

if TYPE_CHECKING:
    from decimal import Decimal

_WORKER = Employment(
    ccnl_id="portieri-fabbricati-confedilizia",
    level_code="A4",
    contract_type=Permanent(),
    pension_fund=NoPensionFund(),
)


def _input(
    level: str,
    tasks: dict[str, Decimal] | None,
    elements: tuple[IndividualElement, ...] = (),
    run: PayrollRun | None = None,
) -> PeriodInput:
    """Use the porter fixture with chosen task and individual elements.

    Returns:
        The public payroll input.
    """
    payroll = run or PayrollRun.regular(2026, 3)
    return PeriodInput(
        run=payroll,
        payment_date=date(2026, payroll.month, 27),
        employment=replace(
            _WORKER,
            level_code=level,
            assigned_tasks=tasks,
            individual_elements=elements,
        ),
        employer=EmployerProfile(headcount=Headcount(1)),
    )


def _issues(
    level: str, tasks: dict[str, Decimal] | None, run: PayrollRun | None = None
) -> dict[str, CalculationIssue]:
    """Read the notices in a complete payslip.

    Returns:
        The task issues by code.
    """
    result = PayrollEngine.bundled().calculate_period(_input(level, tasks, run=run))
    return {i.code: i for i in result.issues if i.code.startswith("assigned_task")}


def test_the_notices_of_a_porter_with_lodging() -> None:
    """Every task is unstated and the on-call duty is paid all the same."""
    found = _issues("A4", None)
    unstated = found["assigned_tasks_unstated"]
    default = found["assigned_task_by_default"]

    assert len(found) == 2
    for issue in (unstated, default):
        assert issue.capability == "base_salary"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.fact == "assigned_tasks"
        assert not issue.blocks
    assert unstated.message.startswith(
        "the CCNL pays an allowance for each task entrusted (cadastral_rooms, lifts, "
    )
    assert "on_call" not in unstated.message
    assert unstated.message.endswith("is paid; state Employment.assigned_tasks")
    assert default.message == (
        "part of the full-time contract, paid without being stated: on_call "
        "(Reperibilità (art. 46)); Employment.assigned_tasks leaves it out with 0"
    )
