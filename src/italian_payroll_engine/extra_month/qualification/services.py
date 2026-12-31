"""Month qualification of extra-month ratei: the CCNL rule and termination ratei.

The days of absences that suspend accrual do not count towards a month.
The days of absences whose suspension is not stated count, and mark the
rateo they could change as undetermined.  An extra month whose next
payment falls outside the employment is liquidated on the regular run of
the termination month.

The rule comes from ``parameters.accrual_rule`` when the bundle holds the
signed clause.  Without it the engine default applies (a month counts with
at least 15 accruing days) and the rule carries a ``missing`` provenance
record: a run whose rateo depends on the threshold, because a month of its
window accrued for part of its days, reports the rule as unsourced.
"""

from __future__ import annotations

from dataclasses import replace
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.accrual.rules import unaccrued_days
from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.employment.apprentice.inputs import Apprentice
from italian_payroll_engine.employment.category.models import parse_worker_category
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.injury.rules import late_injury_days
from italian_payroll_engine.extra_month.models import (
    DEFAULT_MONTH_ACCRUAL_RULE,
    MonthAccrualRule,
)
from italian_payroll_engine.extra_month.probation.rules import probation_exit_exclusion
from italian_payroll_engine.extra_month.schedule.rules import due_at_the_end
from italian_payroll_engine.extra_month.sickness.rules import late_sickness_days
from italian_payroll_engine.extra_month.unpaid.rules import (
    deducts_unpaid_periods,
    unpaid_days,
    unplaced_days,
)
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.sickness.cumulation.worker.models import worker_facts

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.calendar.models import WorkCalendar
    from italian_payroll_engine.compensation.accrual_rule.models import (
        ExtraMonthAccrualRule,
    )
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.inputs import WorkPattern
    from italian_payroll_engine.employment.inputs import Employment
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.extra_month.parental.services import KindDays
    from italian_payroll_engine.extra_month.probation.models import (
        ProbationExitExclusion,
    )
    from italian_payroll_engine.extra_month.schedule.models import ExtraMonthSchedule
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
    from italian_payroll_engine.sickness.models import SicknessEpisode


__all__ = [
    "MISSING_ACCRUAL_PROVENANCE",
    "accrual_rule_id",
    "month_accrual_rule",
    "non_accruing_days",
    "run_non_accruing_days",
    "termination_settlements",
    "unknown_accrual_days",
    "worker_accrual_rule",
]


def non_accruing_days(
    events: Iterable[WorkEvent],
    ccnl: CCNL | None = None,
    worker: SicknessWorker | None = None,
    recorded: Iterable[SicknessEpisode] = (),
) -> frozenset[date]:
    """Return the days of the year's absences that suspend accrual.

    Args:
        events: Every event of the year, of any run.
        ccnl: The contract, whose clauses may end the accrual of a long
            injury or sickness and suspend it in an unpaid parental leave.
        worker: The facts of a clause by seniority or within the comporto.
        recorded: The sickness episodes the opening state records.

    Returns:
        Every calendar day of an :class:`AbsenceEvent` with
        ``suspends_accrual`` set, of an extraordinary leave and a recall to
        arms, which accrue no 13th (``unaccrued_days``), of a work injury
        past the days its clause sets (``late_injury_days``) and of a
        sickness past the comporto (``late_sickness_days``).
    """
    events = tuple(events)
    return (
        _absence_days(events, suspends=True)
        | unaccrued_days(events, ccnl)
        | late_injury_days(events, ccnl, None if worker is None else worker.seniority)
        | late_sickness_days(events, recorded, ccnl, worker)
    )


def run_non_accruing_days(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> frozenset[date]:
    """Return the days of the absences one run knows that suspend accrual.

    Returns:
        Its :func:`non_accruing_days`, recorded too, and :func:`unpaid_days`.
    """
    recorded = request.opening_state.accrual.sickness_episodes
    worker = worker_facts(request, load_national_holidays())
    days = non_accruing_days(request.events, ccnl, worker, recorded)
    return days | unpaid_days(request.events, ccnl, request)


def unknown_accrual_days(
    events: Iterable[WorkEvent],
    ccnl: CCNL | None,
    worker: PeriodCalculationRequest | Employment,
) -> frozenset[date]:
    """Return the days of the year's absences whose suspension is not stated.

    Args:
        events: Every event of the year, of any run.
        ccnl: The contract, whose clause may decide in place of the caller.
        worker: Who states the hours and the days of the week.

    Returns:
        Every day of an :class:`AbsenceEvent` of unstated ``suspends_accrual``;
        the :func:`unplaced_days` alone under a clause on the unpaid periods.
    """
    if ccnl is not None and deducts_unpaid_periods(ccnl):
        return unplaced_days(events, ccnl, worker)
    return _absence_days(events, suspends=None)


def _absence_days(
    events: Iterable[WorkEvent], *, suspends: bool | None
) -> frozenset[date]:
    absences = (e for e in events if isinstance(e, AbsenceEvent))
    return frozenset(
        d for e in absences if e.suspends_accrual is suspends for d in e.days
    )


def termination_settlements(
    calendar: WorkCalendar,
    employment_period: EmploymentPeriod | None,
    non_accruing_days: frozenset[date],
    rule: MonthAccrualRule = DEFAULT_MONTH_ACCRUAL_RULE,
    unknown_days: frozenset[date] = frozenset(),
    pattern: WorkPattern | None = None,
    kind_days: KindDays | None = None,
    payment_dates: dict[str, date] | None = None,
) -> dict[str, tuple[ExtraMonthAccrual, ...]]:
    """Return the ratei the last run of an employment ending this year pays.

    An extra month whose next payment after the termination month falls
    outside the employment is liquidated on the regular run of the
    termination month.  A payment in that month but after its last employed
    day is also liquidated there when ``payment_dates`` are supplied, and so
    is the window closed before the termination month whose payment
    ``payment_dates`` defers past the last employed day: its ratei were
    matured and no run pays them.  Its
    window is the one of that next payment (the
    following year when the payment month precedes the termination month),
    clipped to the hire date and counted up to the termination date with
    ``rule``; the days of ``unknown_days`` count as accruing and mark
    an accrual they change as undetermined, the months ``pattern``
    does not work accrue nothing, and the days of ``kind_days`` accrue
    nothing of their extra month only.  A signed exclusion can take an
    installment out of the settlement on probation exit.

    Returns:
        The accruals keyed by the ``run_id`` of the termination month's
        regular run, empty when the employment does not end in the year.
    """
    if employment_period is None or employment_period.ended_on is None:
        return {}
    ended_on = employment_period.ended_on
    if ended_on.year != calendar.year:
        return {}
    own = {} if kind_days is None else kind_days
    dates = {} if payment_dates is None else payment_dates

    def accrual(extra: ExtraMonthSchedule, year: int) -> ExtraMonthAccrual:
        return ExtraMonthAccrual.of(
            extra,
            year,
            employment_period,
            non_accruing_days=non_accruing_days | own.get(extra.kind, frozenset()),
            rule=rule,
            unknown_days=unknown_days,
            pattern=pattern,
        )

    accruals = tuple(
        accrual(extra, year)
        for extra in due_at_the_end(calendar, employment_period, rule)
        for year in settlement_years(
            extra, ended_on, dates.get(extra.kind.value, ended_on)
        )
    )
    return {PayrollRun.regular(calendar.year, ended_on.month).run_id: accruals}


def settlement_years(
    extra: ExtraMonthSchedule, ended_on: date, payment_date: date
) -> tuple[int, ...]:
    """Return the payment years whose unpaid windows the termination settles.

    Returns:
        The current unpaid window and, for rolling accrual, the next window
        if already started. An advance never accrues next year's twelfths.
    """
    month, year = ended_on.month, ended_on.year
    unpaid = extra.payment_month > month or payment_date > ended_on
    current = (year,) if unpaid else ()
    if extra.advances or extra.payment_month >= month:
        return current
    return (*current, year + 1)


#: Provenance of the engine default applied for a CCNL without the clause.
MISSING_ACCRUAL_PROVENANCE = RuleProvenance(
    status=ProvenanceStatus.MISSING,
    note=(
        "No signed CCNL text in the bundle states when a fraction of a month "
        "counts for the extra-month ratei; the engine default (at least 15 "
        "days) applies."
    ),
)


def accrual_rule_id(ccnl: CCNL) -> str:
    """Return the identifier of the accrual rule of ``ccnl``.

    Returns:
        ``<ruleset id>:parameters.accrual_rule``.
    """
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    return f"{name}:parameters.accrual_rule"


def month_accrual_rule(
    ccnl: CCNL, category: WorkerCategory | None = None
) -> MonthAccrualRule:
    """Return the rule the ratei of a worker of ``category`` are counted with.

    A CCNL whose clause differs by category (Lavanderie industriali arts.
    111 and 120) holds the clause of each in ``accrual_rule_by_category``
    and that of the others in ``accrual_rule``; for it an unknown category
    reads no clause.

    Returns:
        The CCNL clause with its provenance, or the engine default with a
        ``missing`` provenance when the bundle has no clause for the worker.
    """
    by_category = ccnl.parameters.accrual_rule_by_category
    if category is not None and category in by_category:
        rule = f"{accrual_rule_id(ccnl)}_by_category[{category.value}]"
        return _month_rule(ccnl, by_category[category], rule)
    stored = ccnl.parameters.accrual_rule
    if stored is None or (by_category and category is None):
        return MonthAccrualRule(
            min_days=DEFAULT_MONTH_ACCRUAL_RULE.min_days,
            source=DEFAULT_MONTH_ACCRUAL_RULE.source,
            comparison=DEFAULT_MONTH_ACCRUAL_RULE.comparison,
            rule=accrual_rule_id(ccnl),
            provenance=MISSING_ACCRUAL_PROVENANCE,
        )
    return _month_rule(ccnl, stored)


def worker_accrual_rule(
    ccnl: CCNL,
    level_code: str,
    declared: WorkerCategory | str | None,
    *,
    apprentice: bool = False,
) -> MonthAccrualRule:
    """Return the accrual and settlement rules for the worker of ``level_code``.

    Returns:
        :func:`month_accrual_rule` of the declared category, or of the one
        the level fixes.
    """
    category = parse_worker_category(declared)
    if category is None:
        level = next((lv for lv in ccnl.levels if lv.code == level_code), None)
        category = None if level is None else level.category
    rule = month_accrual_rule(ccnl, category)
    clause = ccnl.parameters.probation_exit_exclusion
    if clause is not None and clause.covers(category, apprentice=apprentice):
        return replace(rule, probation_exit=clause)
    return rule


def worker_probation_exit(
    request: PeriodCalculationRequest, ccnl: CCNL
) -> ProbationExitExclusion | None:
    """Find the operative exclusion for the worker and stated employment dates.

    Returns:
        The signed clause, or ``None`` if it does not apply on this exit.
    """
    rule = worker_accrual_rule(
        ccnl,
        request.level_code,
        request.category,
        apprentice=isinstance(request.contract_type, Apprentice),
    )
    return probation_exit_exclusion(rule.probation_exit, request.employment_period)


def _month_rule(
    ccnl: CCNL, stored: ExtraMonthAccrualRule, rule: str | None = None
) -> MonthAccrualRule:
    """Return the month rule of a stored clause and of the clauses before it.

    Returns:
        The rule, its :attr:`~MonthAccrualRule.previous` built likewise.
    """
    location = stored.provenance.location
    section = None if location is None else location.section
    previous, fourteenth = stored.previous, stored.fourteenth
    return MonthAccrualRule(
        min_days=stored.min_days,
        source=f"CCNL {ccnl.meta.name}: {section or 'accrual clause'}",
        comparison=stored.comparison,
        working_days=stored.working_days,
        unpaid_deducted=stored.unpaid_periods_deducted,
        rule=rule or accrual_rule_id(ccnl),
        provenance=stored.provenance,
        valid_from=stored.valid_from,
        previous=None if previous is None else _month_rule(ccnl, previous, rule),
        fourteenth=None if fourteenth is None else _month_rule(ccnl, fourteenth, rule),
    )
