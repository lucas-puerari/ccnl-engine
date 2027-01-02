"""What the notice indemnity of a run is computed from."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.apprenticeship.completion.rules import training_end
from italian_payroll_engine.apprenticeship.rules import apprentice_pay_level
from italian_payroll_engine.compensation.board.live_in.rules import free_board_value
from italian_payroll_engine.compensation.element.indemnity.rules import (
    extra_months_unpaid,
    hourly_month,
    in_tfr,
    indemnity_allowances,
    lodging_in_kind,
    outside_tfr,
)
from italian_payroll_engine.compensation.intermittent.rules import yearly_payments
from italian_payroll_engine.compensation.seasonal.rules import seasonal_business
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.fixed_term.inputs import FixedTerm
from italian_payroll_engine.employment.full_time.rules import part_time_ratio
from italian_payroll_engine.employment.inputs import Permanent
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.termination.inputs import TerminationTFREvent
from italian_payroll_engine.termination.notice.absences.rules import (
    notice_absences,
    open_absences,
)
from italian_payroll_engine.termination.notice.apprentice.rules import apprentice_notice
from italian_payroll_engine.termination.notice.deferral.rules import deferral_absences
from italian_payroll_engine.termination.notice.fixed_term.rules import closure_covered
from italian_payroll_engine.termination.notice.period.rules import period_terms
from italian_payroll_engine.termination.notice.protection.rules import housed_notice
from italian_payroll_engine.termination.notice.regime.rules import regime_unknown
from italian_payroll_engine.variable_pay.commission.window.rules import (
    Window,
    notice_only_average,
)
from italian_payroll_engine.variable_pay.reflection.services import (
    notice_shift_pay,
    run_pay_share,
)
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    shift_average_outside_tfr,
)
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.calendar.holiday.models import NationalHolidays
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.period.inputs import DismissalGround
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.provenance.source.models import SourceLocation
    from italian_payroll_engine.seniority.inputs import SeniorityFact
    from italian_payroll_engine.termination.notice.models import NoticeRules

__all__ = ["NoticeTerms", "notice_terms"]


@dataclass(frozen=True)
class NoticeTerms:
    """The CCNL notice and the facts of the worker it is read with.

    Attributes:
        rules: The CCNL notice, ``None`` when the CCNL states none.
        level: Level of the worker.
        seniority: Recognised service, ``None`` when not stated.
        category: Category of the worker, ``None`` when not known.
        ended_on: Last day of the employment, ``None`` when not stated.
        ended_by: How the employment ends, ``None`` when not stated.
        just_cause: Whether a dismissal or resignation has a just cause.
        permanent: Whether the contract is open-ended: a permanent one, or
            an apprenticeship without a term (D.Lgs. 81/2015 art. 41 c. 1).
        probation_until: Last day of the probation.
        hired_on: First day of the employment, which selects a cohort's bands.
        week_days: Working days of the full-time week, ``None`` when not
            stated; with the national ``holidays`` it counts a notice in
            working days.
        absences: Sickness and work injuries that suspend the notice (:mod:`.absences`).
        open_absences: Those a clause may suspend a resignation's notice for.
        deferral: The sickness, work injuries and ferie a dismissal notice
            may not start in, by a CCNL that says so (:mod:`.deferral.rules`).
        ground: The ground of a dismissal, ``None`` when not stated.
        disciplinary: Whether a dismissal is disciplinary.
        roles: Roles of the worker, ``None`` when not stated.
        training_hours: Hours of the training a longer resignation notice
            follows (:mod:`.training`), ``None`` when not stated.
        weekly_hours: Contractual weekly hours of the worker, if stated.
        work_pattern: How the worker's scheduled hours fall in the week and year.
        protected_parent: Whether a resignation falls in the protected period
            of a parent (``EmploymentPeriod.naspi_case`` protected
            maternity): D.Lgs. 151/2001 art. 55 cc. 1 and 5 give the
            indemnities of a dismissal and owe no notice.
        training_ended_on: Last day of an apprentice's training.
        fixed_term: The fixed-term contract of the worker.
        closure_covered: Whether the CCNL owes its closure share to the
            employer's business (:func:`.fixed_term.rules.closure_covered`).
        regime_unknown: Whether the CCNL sets the notice by the employer's
            sub-sector (Servizi ambientali art. 69 c. 4) and the run states
            none.
        monthly: Monthly pay of art. 2121 c.c.: base salary, seniority, cash
            allowances, the elements paid by the hour, the pay share of an agreed
            diaria, the shift premium, the free board and lodging, a porter's too,
            the average variable pay of art. 2121 c. 2.
        yearly_payments: Monthly payments of a year (13 or 14).
        extra_unpaid: What the extra months of a year leave out of
            ``monthly``: the elements they do not pay.
        outside_tfr: The elements the TFR leaves out, with their ratei.
        rule: Identifier of the CCNL rule.
        rule_version: Version of the CCNL ruleset.
        month_hours: Hours of the worker's month, for a scheduled notice.
        full_time_month_hours: Full-time divisor for a conventional hours quota.
        source: Location of the clause, if recorded.
    """

    rules: NoticeRules | None
    level: str
    seniority: SeniorityFact | None
    ended_on: date | None
    ended_by: TerminationCause | None
    just_cause: bool | None
    permanent: bool
    monthly: Decimal
    yearly_payments: Decimal
    rule: str
    rule_version: str
    month_hours: Decimal | None = None
    full_time_month_hours: Decimal | None = None
    source: SourceLocation | None = None
    category: WorkerCategory | None = None
    probation_until: date | None = None
    hired_on: date | None = None
    week_days: int | None = None
    holidays: NationalHolidays | None = None
    absences: tuple[tuple[date, date], ...] = ()
    open_absences: tuple[tuple[date, date], ...] = ()
    deferral: tuple[tuple[date, date], ...] = ()
    ground: DismissalGround | None = None
    disciplinary: bool | None = None
    roles: frozenset[str] | None = None
    training_hours: Decimal | None = None
    weekly_hours: Decimal | None = None
    work_pattern: WorkPattern | None = None
    regime_unknown: bool = False
    extra_unpaid: Decimal = Decimal(0)
    outside_tfr: Decimal = Decimal(0)
    protected_parent: bool = False
    training_ended_on: date | None = None
    fixed_term: FixedTerm | None = None
    closure_covered: bool = False
    eligible_death_survivor: bool | None = None

    @property
    def monthly_with_ratei(self) -> Decimal:
        """The monthly pay the indemnities of the notice are measured on.

        Returns:
            The year's pay over twelve (art. 2121 c. 1 c.c.): each element of
            ``monthly`` with the ratei of the extra months that pay it.
        """
        return (self.monthly * self.yearly_payments - self.extra_unpaid) / 12

    def in_tfr(self, amount: Decimal) -> Decimal:
        """Return what an indemnity of ``amount`` adds to the TFR base.

        Returns:
            The amount without the elements the TFR leaves out.
        """
        return in_tfr(amount, self.monthly_with_ratei, self.outside_tfr)


def _seasonal(ctx: RunContext, rules: NoticeRules | None) -> NoticeRules | None:
    """Return the notice of the run, the seasonal bands for a seasonal business.

    Returns:
        ``rules`` with its ``seasonal_bands`` in place of its bands when the
        employer chooses ``seasonal`` (or the CCNL defaults to it); else
        ``rules``.
    """
    if rules is None or not rules.seasonal_bands:
        return rules
    if not seasonal_business(ctx.contract.ccnl, ctx.request.employer.options):
        return rules
    return rules.model_copy(update={"bands": rules.seasonal_bands})


def _fixed_term_resigned(
    ctx: RunContext, rules: NoticeRules | None
) -> NoticeRules | None:
    """Return the notice of a fixed-term worker who resigns, if the CCNL sets one.

    Returns:
        ``rules`` with the bands of its ``fixed_term_resignation`` before
        its own, and its training extensions if it states them, for a fixed
        term ended by the worker's resignation; ``None`` for any other run
        or without the clause.
    """
    clause = None if rules is None else rules.fixed_term_resignation
    period = ctx.request.employment_period
    if (
        rules is None
        or clause is None
        or not isinstance(ctx.request.contract_type, FixedTerm)
        or period is None
        or period.ended_by is not TerminationCause.RESIGNATION
    ):
        return None
    extensions = clause.training_extensions
    return rules.model_copy(
        update={
            "bands": (*clause.bands, *rules.bands),
            "training_extensions": (
                rules.training_extensions if extensions is None else extensions
            ),
        }
    )


def _training_end(ctx: RunContext) -> date | None:
    """Return the last day of training of an apprentice, now or before the run.

    Returns:
        The end of the training the caller states, else the one the track
        of the level dates, of the apprentice of the run or of the one the
        run follows; ``None`` for another worker or when not known.
    """
    request = ctx.request
    contract = request.contract_type
    apprentice = (
        contract if isinstance(contract, Apprentice) else ctx.completed_apprentice
    )
    if apprentice is None:
        return None
    if apprentice.training_ends_on is not None:
        return apprentice.training_ends_on
    period = request.employment_period
    hired_on = None if period is None else period.started_on
    return training_end(
        ctx.contract.ccnl,
        ctx.contract.level,
        apprentice,
        hired_on,
        ctx.contract.tctx.competence,
    )


def _notice_level(ctx: RunContext, rules: NoticeRules | None) -> str:
    """Return the level whose notice band the worker is in.

    Returns:
        The level of the training period of an apprentice, when the CCNL reads
        the notice on it and has one there for the category; the first level of
        a resigning apprentice, when the CCNL asks for it, the hire is within
        its date and the level is stated; else the level of the run.
    """
    contract, period = ctx.request.contract_type, ctx.request.employment_period
    level = ctx.contract.level.code
    if (
        rules is not None
        and rules.apprentice_current_level
        and isinstance(contract, Apprentice)
    ):
        category = ctx.worker_category
        now = apprentice_pay_level(ctx.contract.ccnl, level, contract, category)
        return now if rules.names(now, category) else level
    if rules is None or not rules.apprentice_resignation_initial_level:
        return level
    if period is None or period.ended_by is not TerminationCause.RESIGNATION:
        return level
    until = rules.apprentice_initial_level_until
    if until is not None and period.started_on > until:
        return level
    return (isinstance(contract, Apprentice) and contract.initial_level) or level


def _source(rules: NoticeRules | None, fixed_term: bool) -> SourceLocation | None:
    """Return the provenance of the contract rule when it applies.

    Returns:
        The fixed-term ratio source, ordinary notice source, or none.
    """
    if rules is None:
        return None
    if fixed_term and rules.fixed_term_contract_notice is not None:
        return rules.fixed_term_contract_notice.provenance.location
    return rules.provenance.location


def notice_table(
    rules: NoticeRules | None,
    level: str,
    roles: frozenset[str] | None,
    *,
    fixed_term: bool,
) -> tuple[str, SourceLocation | None]:
    """Resolve a notice table separately from the worker's wage classification.

    Returns:
        The table level and the provenance of the selected clause.
    """
    override = (
        None if rules is None else rules.level_override(level, roles or frozenset())
    )
    if override is not None:
        return override.table_level, override.provenance.location
    return level, _source(rules, fixed_term)


def notice_terms(ctx: RunContext) -> NoticeTerms:
    """Return the notice terms of the run.

    Returns:
        The terms; their ``rules`` are ``None`` without a CCNL notice.
    """
    ccnl, request = ctx.contract.ccnl, ctx.request
    work = ccnl.work_rules
    rules = _seasonal(ctx, None if work is None else work.notice)
    rules = housed_notice(rules, request.service_lodging)
    rules = apprentice_notice(rules, request.contract_type)
    resigned = _fixed_term_resigned(ctx, rules)
    chain = ctx.month_chains.closing
    board = free_board_value(request.events, HourlyTerms(ccnl=ccnl, pay_chain=chain))
    board += lodging_in_kind(chain)
    day = ctx.contract.tctx.competence
    payments = yearly_payments(ccnl, day)
    average, unpaid = notice_shift_pay(ctx, chain, payments)
    unpaid += (notice_only_average(ccnl, request) or 0) * (payments - 12)
    full_month = ccnl.parameters.hourly_divisor.value_at(day)
    month = full_month * (part_time_ratio(request) or 1)
    paid_by_hour = Decimal(0)
    if rules is not None and rules.hourly_elements:
        paid_by_hour = hourly_month(chain, day, month)
    period = request.employment_period
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    hours = request.weekly_hours
    level, source = notice_table(
        rules,
        _notice_level(ctx, rules),
        request.roles,
        fixed_term=isinstance(request.contract_type, FixedTerm),
    )
    return NoticeTerms(
        **period_terms(period),
        rules=rules if resigned is None else resigned,
        level=level,
        seniority=request.seniority,
        eligible_death_survivor=next(
            (
                event.eligible_death_survivor
                for event in request.events
                if isinstance(event, TerminationTFREvent)
                and (period is None or event.event_date == period.ended_on)
            ),
            None,
        ),
        permanent=isinstance(request.contract_type, Permanent)
        or resigned is not None
        or (
            isinstance(request.contract_type, Apprentice)
            and not request.contract_type.fixed_term
        ),
        monthly=chain.base
        + chain.seniority
        + indemnity_allowances(chain)
        + paid_by_hour
        + run_pay_share(ctx, Window.NOTICE)
        + average
        + board,
        month_hours=month,
        full_time_month_hours=full_month,
        yearly_payments=payments,
        extra_unpaid=extra_months_unpaid(chain, payments)
        + unpaid
        + board * (payments - 12),
        outside_tfr=outside_tfr(chain, payments)
        + shift_average_outside_tfr(ccnl, request) * payments / 12,
        rule=f"{name}:work_rules.notice",
        rule_version=str(day.year) if ccnl.ruleset is None else ccnl.ruleset.version,
        source=source,
        category=ctx.worker_category,
        week_days=request.full_time_week_days,
        holidays=ctx.repo.load_national_holidays(),
        absences=notice_absences(ctx, rules),
        open_absences=open_absences(ctx, rules),
        deferral=deferral_absences(ctx, rules),
        roles=request.roles,
        training_ended_on=_training_end(ctx),
        fixed_term=request.contract_type
        if isinstance(request.contract_type, FixedTerm)
        else None,
        closure_covered=closure_covered(
            rules,
            request.employer.subsector,
            seasonal=seasonal_business(ccnl, request.employer.options),
        ),
        weekly_hours=None if hours is None else hours.value,
        work_pattern=request.work_pattern,
        regime_unknown=regime_unknown(ccnl, request),
    )
