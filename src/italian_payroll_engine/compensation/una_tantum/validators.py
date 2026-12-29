"""The issues of an una tantum: its table, the months lost, a hire in its vacancy.

A clause that reduces the una tantum for the months lost
(:attr:`~.models.UnaTantum.period_reductions`) pays none until the caller
states them, and the run names the missing fact.  So does one with a table
for each sub-sector until the employer states its own.  One kept for some ends
of the employment only (:attr:`~.models.UnaTantum.exit_causes`) pays the
installments still to come once the caller states how the employment ended.

A clause that names no period and no reduction
(:attr:`~.models.UnaTantum.whole_in_service`) does not state who is owed the
amount in full either: the run pays it whole and says so for a worker the
other reading would pay less.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.una_tantum.decisions import CAPABILITY
from italian_payroll_engine.compensation.una_tantum.policies import (
    due_installments,
    exit_cause_missing,
    installment_level,
    level_amount,
)
from italian_payroll_engine.compensation.una_tantum.rules import (
    owed_months,
    reductions_missing,
    subsector_missing,
    una_tantum_events,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

__all__ = ["una_tantum_hire_issue", "una_tantum_issues"]


def una_tantum_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the issues of the una tantum the run meets.

    Returns:
        That of the sub-sector, that of the months lost, that of the hire and
        that of the exit, ``None`` for each not raised.
    """
    return (
        _subsector_issue(ctx),
        _reductions_issue(ctx),
        una_tantum_hire_issue(ctx),
        _exit_issue(ctx),
        _role_issue(ctx),
    )


def _role_issue(ctx: RunContext) -> CalculationIssue | None:
    """Report a due installment requiring a past-service role not declared.

    Returns:
        The missing-role notice, or ``None`` if none is due.
    """
    request = ctx.request
    ccnl = ctx.contract.ccnl
    missing = {
        (una.code, installment.required_role)
        for una in ccnl.parameters.una_tantum
        if una.covers_subsector(request.employer.subsector)
        for installment in (
            *due_installments(request, una, ctx.run_kind),
            *(
                i
                for i in una.installments
                if i.paid_in is None and request.roles is None
            ),
        )
        if installment.required_role is not None
        and installment.required_role not in (request.roles or ())
        and level_amount(request, installment, installment_level(request, ccnl, una))
        is not None
    }
    if not missing:
        return None
    names = ", ".join(f"{code}: {role}" for code, role in sorted(missing))
    return CalculationIssue(
        code="una_tantum_required_role_missing",
        capability=CAPABILITY,
        message=(
            f"the una tantum installment requires past service ({names}); "
            "none is paid without the declared Employment.roles fact"
        ),
        status=CalculationStatus.PROVISIONAL,
        fact="roles",
    )


def _exit_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing cause of an exit an una tantum depends on.

    Returns:
        A ``missing_fact`` issue, ``None`` when it is stated or not needed.
    """
    request = ctx.request
    codes = [
        una.code
        for una in ctx.contract.ccnl.parameters.una_tantum
        if una.covers_subsector(request.employer.subsector)
        and exit_cause_missing(request, una, ctx.run_kind)
        and owed_months(request, una)
    ]
    if not codes:
        return None
    return CalculationIssue(
        code="una_tantum_exit_cause_unknown",
        capability=CAPABILITY,
        message=(
            f"the installments still to come of the una tantum {', '.join(codes)} "
            "are due at the end of the employment for some ends only and that of "
            "the worker is not stated: the run pays none of them; state "
            "EmploymentPeriod.ended_by"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="ended_by",
    )


def _subsector_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing sub-sector of an una tantum the worker is owed.

    Returns:
        A ``missing_fact`` issue, ``None`` when it is stated or not needed.
    """
    _, met = una_tantum_events(ctx.request, ctx.contract.ccnl, ctx.run_kind)
    if not subsector_missing(ctx.request, met):
        return None
    codes = ", ".join(una.code for una in met)
    tables = sorted({
        code for una in met for i in una.installments for code in i.subsector_amounts
    })
    return CalculationIssue(
        code="una_tantum_subsector_unknown",
        capability=CAPABILITY,
        message=(
            f"the una tantum {codes} has a table for each sub-sector and that "
            "of the employer is not stated: the run pays none of it; state "
            f"EmployerProfile.subsector, one of {', '.join(tables)}"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="subsector",
    )


def _reductions_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing months lost of an una tantum the worker is owed.

    Returns:
        A ``missing_fact`` issue, ``None`` when they are stated or not needed.
    """
    _, met = una_tantum_events(ctx.request, ctx.contract.ccnl, ctx.run_kind)
    if not reductions_missing(ctx.request, met):
        return None
    codes = ", ".join(una.code for una in met)
    return CalculationIssue(
        code="una_tantum_reduced_months_unknown",
        capability=CAPABILITY,
        message=(
            f"the una tantum {codes} is reduced for the months of the covered "
            "period lost to absences, reduced hours and part time, which are "
            "not stated: the run pays none of it; state "
            "Employment.una_tantum_reduced_months, zero for none"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact="una_tantum_reduced_months",
    )


def una_tantum_hire_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of an una tantum whose full amount is not settled.

    Returns:
        A notice that does not block when the run pays a whole una tantum to
        a worker hired from the first day of its vacancy on, ``None``
        otherwise.
    """
    period = ctx.request.employment_period
    events, met = una_tantum_events(ctx.request, ctx.contract.ccnl, ctx.run_kind)
    una = next(
        (
            u
            for u in met
            if u.whole_in_service
            and any(i.required_role is None for i in u.installments)
        ),
        None,
    )
    if una is None or period is None or not events:
        return None
    if period.started_on < una.covers_from:
        return None
    return CalculationIssue(
        code="una_tantum_hire_share_unstated",
        capability=CAPABILITY,
        message=(
            f"the una tantum {una.code} is paid whole: the CCNL does not state "
            "who is owed it in full. The other reading pays a worker hired from "
            f"{una.covers_from} on in proportion to the months of service up to "
            f"{una.covers_until}, and nothing to a later hire; check it"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=una.readings.months.location,
        cause=IssueCause.RULE,
        blocks=False,
    )
