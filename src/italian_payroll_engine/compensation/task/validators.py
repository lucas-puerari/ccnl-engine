"""What a run says of the tasks entrusted to the worker."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.task.rules import defaulted_tasks, tasks_of
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["task_issues"]

_FACT = "assigned_tasks"
#: Notice of a level whose task allowances the caller does not state.
UNSTATED = "assigned_tasks_unstated"
#: Notice of a task paid without being stated.
BY_DEFAULT = "assigned_task_by_default"
#: Notice of individual elements that may repeat a task.
REPEATED = "assigned_tasks_beside_individual_elements"


def _notice(code: str, message: str) -> CalculationIssue:
    return CalculationIssue(
        code=code,
        capability="base_salary",
        message=message,
        status=CalculationStatus.PROVISIONAL,
        fact=_FACT,
        blocks=False,
    )


def task_issues(ctx: RunContext) -> tuple[CalculationIssue, ...]:
    """Name the tasks a regular run leaves out, supposes or may count twice.

    Returns:
        Provisional notices that do not block the payment; none on another
        run or at a level the CCNL pays no task.
    """
    request, contract = ctx.request, ctx.contract
    tasks = tasks_of(contract.ccnl, request.level_code, contract.tctx.competence)
    if ctx.payment.run_id.kind != "regular" or not tasks:
        return ()
    issues = []
    owed = defaulted_tasks(request, tasks)
    if request.assigned_tasks is None:
        left = ", ".join(t.code for t in tasks if t not in owed)
        issues.append(
            _notice(
                UNSTATED,
                f"the CCNL pays an allowance for each task entrusted ({left}): "
                "none is stated and none is paid; state Employment.assigned_tasks",
            )
        )
    paid = owed or any((request.assigned_tasks or {}).values())
    if paid and request.individual_elements:
        issues.append(
            _notice(
                REPEATED,
                "the run pays both tasks and individual elements: check that no "
                "element is the allowance of a task, or it is paid twice",
            )
        )
    if owed:
        names = ", ".join(f"{t.code} ({t.description})" for t in owed)
        issues.append(
            _notice(
                BY_DEFAULT,
                f"part of the full-time contract, paid without being stated: {names}; "
                "Employment.assigned_tasks leaves it out with 0",
            )
        )
    return tuple(issues)
