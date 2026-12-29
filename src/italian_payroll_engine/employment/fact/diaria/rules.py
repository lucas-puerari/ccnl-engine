"""Missing average of an agreed diaria on the runs that pay a share of it."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.event.facade import (
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    StudyPermitEvent,
    WorkInjuryEvent,
)
from italian_payroll_engine.leave.deadline.rules import deadline_of, lapsing_year
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.variable_pay.travel.agreed.rules import clause_of

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = [
    "DIARIA_DAYS_FACT",
    "DIARIA_FACT",
    "HOLDING_ABSENCES",
    "TFR_SUSPENSIONS",
    "diaria_issue",
    "pays_lapsed_permits",
]

DIARIA_FACT = "agreed_diaria_average"
DIARIA_DAYS_FACT = "agreed_diaria_days"
_EXTRA_MONTHS = frozenset({RunKind.THIRTEENTH, RunKind.FOURTEENTH})
#: Causes of art. 2120 c. 3 c.c., whose days hold the variable elements in the TFR.
TFR_SUSPENSIONS = (
    GenderViolenceLeaveEvent,
    MaternityLeaveEvent,
    PaternityLeaveEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
#: Absences whose CCNL pay holds the variable elements.  Not the recall to arms: its
#: indemnity is that of the law.
HOLDING_ABSENCES = (
    GenderViolenceLeaveEvent,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    PollingDutyEvent,
    SicknessEpisode,
    StudyPermitEvent,
    WorkInjuryEvent,
)
#: Absences the diaria share enters, in the pay or in the TFR alone.
_READING = (*HOLDING_ABSENCES, *TFR_SUSPENSIONS)


def pays_lapsed_permits(ctx: RunContext) -> bool:
    """Return whether the run is one that pays the permits past their deadline.

    Returns:
        ``True`` on the regular run of the deadline the employer chose.
    """
    work = ctx.contract.ccnl.work_rules
    leave = None if work is None else work.leave_rules
    deadline = deadline_of(leave, ctx.request.period_id.month)
    if deadline is None or ctx.run_kind is not RunKind.REGULAR:
        return False
    request = ctx.request
    return lapsing_year(deadline, request.period_id, request.employer) is not None


def _days_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of the days without the diaria that are not stated.

    Returns:
        A provisional notice that does not block the payment, on a regular
        run of a worker with an average diaria; else ``None``.
    """
    request = ctx.request
    if (
        ctx.run_kind is not RunKind.REGULAR
        or not request.agreed_diaria_average
        or request.agreed_diaria_days is not None
    ):
        return None
    return CalculationIssue(
        code="agreed_diaria_days_unknown",
        capability="base_salary",
        message=(
            "the part of the diaria fissa that is pay is due also for the paid "
            "days without the diaria that no event states (the weekday holidays "
            "not spent travelling, the union permits), which are not stated: the "
            "run pays none; state PeriodFacts.agreed_diaria_days, zero for none"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=DIARIA_DAYS_FACT,
        blocks=False,
    )


def diaria_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an agreed diaria whose average or days are missing.

    Returns:
        A provisional notice that does not block the payment, on an extra
        month, a month with a paid absence, the month that pays the permits
        past their deadline or the run that closes the employment of a level
        whose agreed diaria is pay in part; with the average stated, that of
        the days without the diaria (:func:`_days_issue`); else ``None``.
    """
    request = ctx.request
    clause = clause_of(ctx.contract.ccnl, request.level_code, request.held_roles)
    if clause is None:
        return None
    if request.agreed_diaria_average is not None:
        return _days_issue(ctx)
    reads = (
        ctx.run_kind in _EXTRA_MONTHS
        or ctx.closes_employment
        or any(isinstance(event, _READING) for event in request.events)
        or pays_lapsed_permits(ctx)
    )
    if not reads:
        return None
    return CalculationIssue(
        code="agreed_diaria_average_unknown",
        capability="base_salary",
        message=(
            f"{clause.pay_share:.0%} of a diaria fissa agreed with the worker is "
            "pay for the extra months, the ferie, the paid permits, the sickness, "
            "injury, maternity and gender-violence leave (in the last at the "
            "employer's charge, as the law does not say that INPS refunds it), "
            "for the TFR of these and of the compulsory paternity leave, and "
            "the indemnities of the termination, and its monthly average is not "
            "stated: the run pays none; state PeriodFacts.agreed_diaria_average, zero "
            "for a worker without a diaria fissa"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact=DIARIA_FACT,
        blocks=False,
    )
