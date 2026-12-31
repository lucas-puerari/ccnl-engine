"""Annual day-based exam, selection and training leave."""

from __future__ import annotations

from decimal import ROUND_CEILING, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.leave.handlers import LEAVE, PAID_IN_MONTHLY_PAY

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.leave.study.inputs import StudyPermitEvent
    from italian_payroll_engine.leave.study.models import StudyPermitAllowance


def day_permit(
    event: StudyPermitEvent, allowance: StudyPermitAllowance, ctx: _EventHandlerCtx
) -> EventEffect:
    """Check one certified paid day against its annual grant.

    Returns:
        The leave decision or a missing-use blocker; approved time is already
        in ordinary monthly pay.

    Raises:
        InvalidInputError: When the annual grant is exhausted or not a day bank.
    """
    cap = allowance.annual_days
    if cap is None:
        msg = "The agreement has no annual day grant for this permit"
        raise InvalidInputError(msg, field="StudyPermitEvent.kind", feature=LEAVE)
    grant = Decimal(cap)
    before = event.days_taken_before
    if before is None:
        return EventEffect(
            issues=[
                CalculationIssue(
                    code="exam_day_use_unknown",
                    message="State prior paid exam days in the same calendar year",
                    status=CalculationStatus.INCOMPLETE,
                    capability=LEAVE,
                    cause=IssueCause.CONDITION,
                    fact="days_taken_before",
                )
            ]
        )
    divisor = allowance.four_day_week_divisor
    if ctx.hourly.full_time_week_days == 4 and divisor is not None:
        grant = (grant * 4 / divisor).to_integral_value(rounding=ROUND_CEILING)
    source = allowance.provenance.location
    path = f"work_rules.study_permits.{event.kind}"
    term = allowance.fixed_term_bank
    if term is not None and ctx.fixed_term_leave is not None:
        grant = term.limit(grant, ctx.fixed_term_leave, event.event_date)
        source = term.provenance.location
        path += ".fixed_term_bank"
    if before + 1 > grant:
        msg = f"StudyPermitEvent: day {before + 1} exceeds the paid grant of {grant}"
        raise InvalidInputError(
            msg, field="StudyPermitEvent.days_taken_before", feature=LEAVE
        )
    decision = CalculationDecision(
        capability=LEAVE,
        status=CalculationStatus.FINAL,
        reason_code=PAID_IN_MONTHLY_PAY,
        rule=ctx.hourly.rule_of(path),
        rule_version=ctx.hourly.version,
        inputs={
            "days_taken_before": Decimal(before),
            "days_granted": grant,
            "hours": event.hours,
        },
        source=source,
        amount=Decimal(0),
    )
    return EventEffect(decisions=[decision])
