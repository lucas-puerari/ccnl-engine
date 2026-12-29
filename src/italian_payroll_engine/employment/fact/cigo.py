"""Missing employer activity when an agreement can incur CIGO."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def cigo_activity_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return an issue only when the CCNL can incur activity-specific CIGO.

    Returns:
        A provisional issue when a covered employer has not stated its
        activity; otherwise ``None``. The sector-only amount remains shown, or
        that of ``meta.cigo_activity_default``, with a notice that does not
        block the run.
    """
    meta = ctx.contract.ccnl.meta
    if ctx.request.employer.activity is not None or not meta.cigo_activities:
        return None
    default = meta.cigo_activity_default
    return CalculationIssue(
        code="cigo_activity_unknown",
        capability="inps_employer",
        message=(
            "the employer may owe an activity-dependent CIGO contribution; "
            "the sector rate shown does not include that difference: "
            "state EmployerProfile.activity"
        )
        if default is None
        else (
            f"the employer states no activity and is charged the CIGO of {default}, "
            "that of the firms of the CCNL; state EmployerProfile.activity when it "
            "carries out another one"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="activity",
        blocks=default is None,
    )
