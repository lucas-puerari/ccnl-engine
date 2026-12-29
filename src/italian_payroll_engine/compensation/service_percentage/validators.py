"""The notices of a run that pays a worker by the service percentage.

Pubblici esercizi, arts. 166-179, set no guaranteed minimum: a percentage
below the table pay is paid as received, and said.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.service_percentage.policies import (
    PERCENTAGE_FACT,
    PercentageBasis,
    service_percentage,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["BELOW_TABLE", "INDEMNITY_ON_TABLE", "service_percentage_issues"]

#: Code of the notice of a month paid less than the table.
BELOW_TABLE = "service_percentage_below_table"
#: Code of the notice of a notice indemnity on the table pay.
INDEMNITY_ON_TABLE = "service_percentage_notice_on_table"


def _below_table(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a percentage below the table pay of the month.

    Returns:
        A notice that does not block, ``None`` for any other worker, a month
        without percentage or one paid at least the table.
    """
    basis = ctx.proration.hourly
    if not isinstance(basis, PercentageBasis) or not basis.received:
        return None
    paid, table = ctx.chain.base, basis.on_table(ctx.regular_chain).base
    if paid >= table:
        return None
    return CalculationIssue(
        code=BELOW_TABLE,
        capability="base_salary",
        message=(
            f"the service percentage and the days paid on the table come to "
            f"{paid}, less than the {table} of the table pay of the level in "
            "the month: the CCNL sets no guaranteed minimum for the "
            "percentage-paid staff, the amount received is paid; check it, "
            "the days of leave and the holidays stated"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=PERCENTAGE_FACT,
        blocks=False,
    )


def _indemnity(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a notice indemnity of a percentage-paid worker.

    Returns:
        A notice that does not block, ``None`` for any other worker or a run
        without the notice of a termination.
    """
    request = ctx.request
    if service_percentage(
        ctx.contract.ccnl, request.roles, request.level_code
    ) is None or not any(isinstance(e, NoticeIndemnityEvent) for e in request.events):
        return None
    return CalculationIssue(
        code=INDEMNITY_ON_TABLE,
        capability="termination_notice",
        message=(
            "the notice indemnity of a worker paid by the service percentage "
            "is owed on the average of the last three years (art. 2121 c.c., "
            "CCNL art. 179 c. 2), which the run does not hold: it is computed "
            "on the table pay, as art. 179 c. 3 does when the average is not "
            "possible"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.RULE,
        blocks=False,
    )


def service_percentage_issues(
    ctx: RunContext,
) -> tuple[CalculationIssue | None, ...]:
    """Return the notices of a run paying by the service percentage.

    Returns:
        The notice of a month below the table and the one of a notice
        indemnity on it, each ``None`` when not raised.
    """
    return _below_table(ctx), _indemnity(ctx)
