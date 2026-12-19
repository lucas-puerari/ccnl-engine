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

from datetime import timedelta
from typing import TYPE_CHECKING

from ccnl_engine.absence.insured.inputs import WorkInjuryEvent
from ccnl_engine.employment.category.models import parse_worker_category
from ccnl_engine.event.facade import AbsenceEvent, ExtraordinaryLeaveEvent
from ccnl_engine.extra_month.days import absence_days
from ccnl_engine.extra_month.models import (
    DEFAULT_MONTH_ACCRUAL_RULE,
    ExtraMonthAccrual,
    MonthAccrualRule,
)
from ccnl_engine.provenance.source.rule.models import ProvenanceStatus, RuleProvenance
from ccnl_engine.run.models import PayrollRun

if TYPE_CHECKING:
    from collections.abc import Iterable
    from datetime import date

    from ccnl_engine.absence.insured.injury_models import InjuryRules
    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.calendar.models import WorkCalendar
    from ccnl_engine.compensation.accrual_rule.models import ExtraMonthAccrualRule
    from ccnl_engine.employment.category.models import WorkerCategory
    from ccnl_engine.employment.fact.inputs import WorkPattern
    from ccnl_engine.employment.period.inputs import EmploymentPeriod
    from ccnl_engine.event.facade import WorkEvent
    from ccnl_engine.extra_month.parental.services import KindDays
    from ccnl_engine.extra_month.schedule.models import ExtraMonthSchedule


__all__ = [
    "MISSING_ACCRUAL_PROVENANCE",
    "accrual_rule_id",
    "month_accrual_rule",
    "non_accruing_days",
    "termination_settlements",
    "unknown_accrual_days",
    "worker_accrual_rule",
]


def non_accruing_days(
    events: Iterable[WorkEvent], ccnl: CCNL | None = None
) -> frozenset[date]:
    """Return the days of the year's absences that suspend accrual.

    Args:
        events: Every event of the year, of any run.
        ccnl: The contract, whose injury clause may end the accrual of a
            long injury (``InjuryRules.extra_months_until``).

    Returns:
        Every calendar day of an :class:`AbsenceEvent` with
        ``suspends_accrual`` set, of an extraordinary leave, which accrues
        no 13th (art. 42 c. 5-quinquies D.Lgs. 151/2001), and of a work
        injury past the ``extra_months_until`` day of ``injury``.
    """
    leave = {
        event.started_on + timedelta(days=i)
        for event in events
        if isinstance(event, ExtraordinaryLeaveEvent)
        for i in range((event.ended_on - event.started_on).days + 1)
    }
    return (
        _absence_days(events, suspends=True)
        | leave
        | _late_injury_days(events, _injury(ccnl))
    )


def _injury(ccnl: CCNL | None) -> InjuryRules | None:
    rules = None if ccnl is None else ccnl.work_rules
    insured = None if rules is None else rules.insured_absence
    return None if insured is None else insured.injury


def _late_injury_days(
    events: Iterable[WorkEvent], injury: InjuryRules | None
) -> frozenset[date]:
    until = None if injury is None else injury.extra_months_until
    if until is None:
        return frozenset()
    return frozenset(
        day
        for event in events
        if isinstance(event, WorkInjuryEvent)
        for day in absence_days(event.injury_on, event.ended_on)
        if (day - event.injury_on).days >= until
    )


def unknown_accrual_days(events: Iterable[WorkEvent]) -> frozenset[date]:
    """Return the days of the year's absences whose suspension is not stated.

    Args:
        events: Every event of the year, of any run.

    Returns:
        Every calendar day of an :class:`AbsenceEvent` whose
        ``suspends_accrual`` is ``None``.
    """
    return _absence_days(events, suspends=None)


def _absence_days(
    events: Iterable[WorkEvent], *, suspends: bool | None
) -> frozenset[date]:
    days: set[date] = set()
    for event in events:
        if isinstance(event, AbsenceEvent) and event.suspends_accrual is suspends:
            last = event.end_date or event.event_date
            days |= absence_days(event.event_date, last)
    return frozenset(days)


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
    nothing of their extra month only.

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

    accruals: list[ExtraMonthAccrual] = []
    for extra in calendar.extra_months:
        paid_after = dates.get(extra.kind.value, ended_on) > ended_on
        if extra.payment_month < ended_on.month:
            if paid_after:
                accruals.append(accrual(extra, calendar.year))
            accruals.append(accrual(extra, calendar.year + 1))
        elif extra.payment_month > ended_on.month or paid_after:
            accruals.append(accrual(extra, calendar.year))
    return {PayrollRun.regular(calendar.year, ended_on.month).run_id: tuple(accruals)}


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
    ccnl: CCNL, level_code: str, declared: WorkerCategory | str | None
) -> MonthAccrualRule:
    """Return the accrual rule of the worker of ``level_code``.

    Returns:
        :func:`month_accrual_rule` of the declared category, or of the one
        the level fixes.
    """
    category = parse_worker_category(declared)
    if category is None:
        level = next((lv for lv in ccnl.levels if lv.code == level_code), None)
        category = None if level is None else level.category
    return month_accrual_rule(ccnl, category)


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
        rule=rule or accrual_rule_id(ccnl),
        provenance=stored.provenance,
        valid_from=stored.valid_from,
        previous=None if previous is None else _month_rule(ccnl, previous, rule),
        fourteenth=None if fourteenth is None else _month_rule(ccnl, fourteenth, rule),
    )
