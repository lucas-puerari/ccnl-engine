"""What a run says of the tasks."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.compensation.task.validators import task_issues
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.inputs import IndividualElement, NoPensionFund, Permanent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository

_WORKER = Employment(
    ccnl_id="portieri-fabbricati-confedilizia",
    level_code="A4",
    contract_type=Permanent(),
    pension_fund=NoPensionFund(),
)
_EXTRA = (IndividualElement("superminimo", Decimal(50)),)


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


@pytest.mark.parametrize(
    ("level", "tasks", "elements", "codes"),
    [
        ("A3", {}, (), set()),
        ("A3", {}, _EXTRA, set()),
        ("A3", {"lifts": Decimal(1)}, (), set()),
        ("A3", None, _EXTRA, {"assigned_tasks_unstated"}),
        (
            "A3",
            {"lifts": Decimal(1)},
            _EXTRA,
            {"assigned_tasks_beside_individual_elements"},
        ),
        ("A4", {"on_call": Decimal(0)}, (), set()),
        ("A4", {"on_call": Decimal(0)}, _EXTRA, set()),
        (
            "A4",
            {},
            _EXTRA,
            {
                "assigned_task_by_default",
                "assigned_tasks_beside_individual_elements",
            },
        ),
        (
            "A4",
            None,
            _EXTRA,
            {
                "assigned_tasks_unstated",
                "assigned_task_by_default",
                "assigned_tasks_beside_individual_elements",
            },
        ),
        ("C3", None, (), set()),
    ],
)
def test_a_run_says_only_what_it_supposes(
    level: str,
    tasks: dict[str, Decimal] | None,
    elements: tuple[IndividualElement, ...],
    codes: set[str],
) -> None:
    """Nothing when the tasks are stated and nothing can repeat them."""
    request = _input(level, tasks, elements).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    issues = task_issues(ctx)
    assert tuple(issue.code for issue in issues) == tuple(
        code
        for code in (
            "assigned_tasks_unstated",
            "assigned_tasks_beside_individual_elements",
            "assigned_task_by_default",
        )
        if code in codes
    )
    assert all(
        (issue.capability, issue.status, issue.fact, issue.cause, issue.blocks)
        == (
            "base_salary",
            CalculationStatus.PROVISIONAL,
            "assigned_tasks",
            IssueCause.FACT,
            False,
        )
        for issue in issues
    )


def test_an_extra_month_repeats_no_notice() -> None:
    """The regular run of the month says it."""
    request = _input(
        "A4", None, run=PayrollRun.thirteenth(2026, 12)
    ).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    assert task_issues(ctx) == ()
