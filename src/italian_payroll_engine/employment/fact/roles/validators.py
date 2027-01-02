"""Missing worker-role facts for role-dependent remuneration."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.supplement.rules import (
    role_supplements,
)
from italian_payroll_engine.compensation.holiday_bonus.services import bonus_needs_roles
from italian_payroll_engine.compensation.presence.rules import rates_of
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.employment.category.models import QUADRO_ROLE
from italian_payroll_engine.employment.inputs import FixedTerm
from italian_payroll_engine.event.facade import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    PieceworkEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.variable_pay.piecework.element.rules import (
    profit_minimum_issue,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.event.types import WorkEvent
    from italian_payroll_engine.period.context.services import RunContext

ROLES_FACT = "roles"
#: Notice of an allowance of a role few workers hold, the roles not stated.
UNCOMMON_ROLE_UNSTATED = "uncommon_role_unstated"
#: Notice of premiums that may miss the minimum profit of a pieceworker.
PIECEWORKER_ROLE_UNSTATED = "pieceworker_role_unstated"


def _asks_unstated_roles(allowance: Allowance, category: WorkerCategory | None) -> bool:
    """Return whether an allowance turns on a role the category does not state.

    Returns:
        ``False`` without a role, and when the only one is the role of the
        quadri and the employment states the category.
    """
    asked = {allowance.role, *allowance.also_roles, *allowance.excluded_roles}
    settled = {None} if category is None else {None, QUADRO_ROLE}
    return not asked <= settled


def _open_to(allowance: Allowance, ctx: RunContext) -> bool:
    """Return whether the hire date may give the worker the allowance.

    Returns:
        ``False`` for a worker hired after its ``in_service_on``; ``True``
        when the hire date is not stated.
    """
    period, day = ctx.request.employment_period, allowance.in_service_on
    return day is None or period is None or period.started_on <= day


def roles_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the missing-fact issue of unknown roles on a role-gated level.

    Returns:
        An incomplete issue naming ``roles`` when the roles are not stated
        and the level has an allowance restricted to a role in force on the
        competence date, else ``None``.  An allowance of the workers in
        service on a day (``in_service_on``) does not need the roles of a
        worker hired after it: the run leaves it out whatever the roles.
        One of an ``uncommon_role`` has :func:`uncommon_role_issue` instead.
        One of the quadri alone does not when the category is stated.
    """
    if ctx.request.roles is not None:
        return None
    competence = ctx.contract.tctx.competence
    gated = sorted(
        [
            a.code
            for a in ctx.contract.level.fixed_allowances
            if _asks_unstated_roles(a, ctx.request.category)
            and not a.uncommon_role
            and a.monthly.applies_on(competence)
            and _open_to(a, ctx)
        ]
        + [
            a.code
            for a in ctx.contract.ccnl.parameters.daily_presence_allowances
            if (a.role is not None or a.excluded_role is not None)
            and not a.uncommon_role
            and a.rate.applies_on(competence)
        ]
    )
    rules = ctx.contract.ccnl.parameters.seniority_increments
    if ctx.chain.seniority > 0:
        gated.extend(
            role
            for role, amounts in rules.amount_by_level_by_role.items()
            if ctx.contract.level.code in amounts
            and amounts[ctx.contract.level.code].applies_on(competence)
        )
    bonus = ctx.contract.ccnl.parameters.holiday_bonus
    if bonus is not None and bonus_needs_roles(ctx, bonus):
        gated.append(bonus.code)
    if not gated:
        return None
    return CalculationIssue(
        code="roles_unknown",
        capability="base_salary",
        message=(
            f"the level pays elements restricted to a role ({', '.join(gated)}) "
            "and the roles of the worker are not stated: the amounts shown "
            "are those of a worker without that role; state Employment.roles "
            "(an empty set for none)"
        ),
        status=CalculationStatus.INCOMPLETE,
        fact=ROLES_FACT,
    )


def _limited_start_issue(
    ctx: RunContext, held: frozenset[str]
) -> CalculationIssue | None:
    """Ask for a hire date before paying a limited fixed-term allowance.

    Returns:
        The missing-fact issue, or none if the hire date is known.
    """
    if ctx.request.employment_period is not None:
        return None
    limit = next(
        (
            a.fixed_term_limit
            for a in ctx.contract.level.fixed_allowances
            if a.fixed_term_limit is not None and a.fixed_term_limit.role in held
        ),
        None,
    )
    if limit is None:
        return None
    return CalculationIssue(
        code="fixed_term_allowance_start_unknown",
        capability="base_salary",
        message=(
            "the allowance is limited by the length of the appointment "
            "in each pay year; state EmploymentPeriod.started_on; "
            "the allowance is withheld meanwhile"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        source=limit.provenance.location,
    )


def fixed_term_appointment_issue(ctx: RunContext) -> CalculationIssue | None:
    """Explain an unpaid allowance restricted to a fixed-term appointment.

    Returns:
        A provisional notice if the required appointment is not stated.
    """
    if not isinstance(ctx.request.contract_type, FixedTerm):
        return None
    held = ctx.request.roles or frozenset()
    if issue := _limited_start_issue(ctx, held):
        return issue
    missing = [
        a
        for a in ctx.contract.level.fixed_allowances
        if (
            (a.fixed_term_role is not None and a.fixed_term_role not in held)
            or (a.fixed_term_roles and held.isdisjoint(a.fixed_term_roles))
        )
        and a.monthly.applies_on(ctx.contract.tctx.competence)
    ]
    if not missing:
        return None
    names = ", ".join(sorted(a.code for a in missing))
    roles = ", ".join(
        sorted(
            r
            for a in missing
            for r in (
                (a.fixed_term_role,)
                if a.fixed_term_role is not None
                else a.fixed_term_roles
            )
        )
    )
    return CalculationIssue(
        code="fixed_term_appointment_allowance",
        capability="base_salary",
        message=(
            f"the agreement pays {names} on a fixed term only to some "
            f"appointments: state the role ({roles}) in Employment.roles, "
            "without it nothing is paid"
        ),
        status=CalculationStatus.PROVISIONAL,
        source=(
            missing[0].fixed_term_limit.provenance.location
            if missing[0].fixed_term_limit is not None
            else missing[0].provenance.location
            if missing[0].provenance
            else None
        ),
        fact=ROLES_FACT,
    )


def _unanswered(allowance: Allowance, ctx: RunContext) -> bool:
    """Return whether the caller leaves the role of ``allowance`` unstated.

    Returns:
        ``True`` without the roles.  With them, even as an empty set, only for
        an allowance of a ``role_group`` none of whose roles the worker holds,
        in force or not.
    """
    held = ctx.request.roles
    if held is None:
        return True
    group = allowance.role_group
    return group is not None and held.isdisjoint(
        a.role for a in ctx.contract.level.fixed_allowances if a.role_group == group
    )


def _noticed(allowance: Allowance, ctx: RunContext) -> bool:
    """Return whether a notice names the role of ``allowance``.

    Returns:
        ``True`` for an uncommon role, and for one of a ``role_group`` when the
        roles are stated, :func:`roles_issue` asking for them otherwise, unless
        they already exclude the allowance or leave out one it also needs.
    """
    if allowance.uncommon_role:
        return True
    held = ctx.request.roles
    return (
        allowance.role_group is not None
        and held is not None
        and held.issuperset(allowance.also_roles)
        and held.isdisjoint(allowance.excluded_roles)
    )


def uncommon_role_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of the allowances of roles few workers hold.

    Returns:
        A provisional, non-blocking notice naming each role and the amount a
        whole month at full time is worth, when the roles are not stated;
        ``None`` when they are, even as an empty set, but for the allowances of
        a ``role_group`` none of the roles is of.  One of the staff in
        service on a day is not named to a worker hired after it, nor one a
        role only takes away.
    """
    level, day = ctx.contract.level, ctx.contract.tctx.competence
    uncommon = [
        a
        for a in level.fixed_allowances
        if _noticed(a, ctx)
        and a.role is not None
        and _unanswered(a, ctx)
        and a.monthly.applies_on(day)
        and _open_to(a, ctx)
    ]
    parameters = ctx.contract.ccnl.parameters
    daily = [
        f"{r.role} ({r.code}, {r.rate.value_at(day)} a day)"
        for r in rates_of(parameters, ctx.request.employment_period)
        if ctx.request.roles is None and r.uncommon_role and r.rate.applies_on(day)
    ]
    if not uncommon and not daily:
        return None
    common = tuple(
        (a, a.monthly.value_at(day))
        for a in level.fixed_allowances
        if not a.role_gated and a.monthly.applies_on(day)
    )
    due = []
    for allowance in uncommon:
        elements = (*common, (allowance, allowance.monthly.value_at(day)))
        priced = role_supplements(
            ctx.contract.ccnl,
            elements,
            level.base_salary.value_at(day),
            ctx.chain.seniority,
            day,
        )
        due.append(f"{allowance.role} ({allowance.code}, {priced[-1][1]} a month)")
    named = ", ".join((*due, *daily))
    missing, answer = (
        ("none of them is", "one of them in Employment.roles")
        if any(a.role_group is not None for a in uncommon)
        else (
            "the roles are not",
            "the role in Employment.roles, or an empty set for none",
        )
    )
    return CalculationIssue(
        code=UNCOMMON_ROLE_UNSTATED,
        capability="base_salary",
        message=(
            f"an allowance is due to a worker with the role {named}, "
            f"at full time, and {missing} stated: it is not paid; state {answer}"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        fact=ROLES_FACT,
        blocks=False,
    )


def _derived_premium(event: WorkEvent) -> bool:
    """Return whether the run computes a premium of the hours of ``event``.

    Returns:
        ``False`` when the caller states the hourly rate or the amount.
    """
    if isinstance(event, OvertimeEvent):
        return event.hourly_rate is None
    premiums = (NightShiftEvent, HolidayWorkEvent, ShiftWorkEvent)
    return isinstance(event, premiums) and event.supplement_amount is None


def pieceworker_issue(ctx: RunContext) -> CalculationIssue | None:
    """Return the notice of premiums in a month with hours of piecework.

    The CCNL measures the premiums of who normally works by piecework on the
    hour raised by the minimum profit, and the run reads that from a role.

    Returns:
        A notice that does not block when the run has both and does not state
        the roles, else ``None``: roles stated, even as an empty set, answer
        for a worker who takes piecework now and then.  ``None`` too when the
        CCNL has no such rule or no minimum profit for the level.
    """
    work = ctx.contract.ccnl.work_rules
    rules = None if work is None else work.piecework
    if (
        rules is None
        or rules.premium_role is None
        or ctx.request.roles is not None
        or rules.minimum_of(ctx.contract.level.code, None) is None
    ):
        return None
    events = ctx.request.events
    if not any(isinstance(e, PieceworkEvent) for e in events) or not any(
        _derived_premium(e) for e in events
    ):
        return None
    return CalculationIssue(
        code=PIECEWORKER_ROLE_UNSTATED,
        capability="piecework",
        message=(
            "the month has hours of piecework and overtime, night, holiday or "
            "shift premiums: for a worker who normally works by piecework the "
            "CCNL measures them on the hour raised by the minimum profit, and "
            f"the amounts shown do not; state {rules.premium_role!r} in "
            "Employment.roles if it is the case, or an empty set if not"
        ),
        status=CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )


def piecework_issues(ctx: RunContext) -> tuple[CalculationIssue | None, ...]:
    """Return the notices of a worker paid by piecework.

    Returns:
        :func:`pieceworker_issue` and
        :func:`~italian_payroll_engine.variable_pay.piecework.element.rules.profit_minimum_issue`.
    """
    return pieceworker_issue(ctx), profit_minimum_issue(ctx)
