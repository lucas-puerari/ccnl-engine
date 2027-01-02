"""The notice of an extra month paid at a level begun after the month of its pay.

A single run is paid at the level the caller states.  Where the clause makes the
extra month the pay of an earlier month (``extra_month_pay``), a level begun
after that month is not the one of that pay; a year plan reads it by itself.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.payment_day.rules import pay_until
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["later_level_issue"]


def later_level_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of a level begun after the month of the pay.

    Returns:
        A provisional notice that does not block the payment; ``None`` when the
        run is no such extra month or the level began by then, or on a day not
        stated.
    """
    request, rules = ctx.request, ctx.contract.ccnl.parameters.extra_month_pay
    until = pay_until(rules, request.run, request.employment_period)
    started = request.level_started_on
    if until is None or started is None or started <= until:
        return None
    return CalculationIssue(
        code="extra_month_level_after_its_pay",
        capability="base_salary",
        message=(
            f"the CCNL pays this extra month at the pay of {until:%Y-%m} and the "
            f"level {request.level_code} began on {started}: state in "
            "Employment.level_code the level of that month"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="level_started_on",
        blocks=False,
    )
