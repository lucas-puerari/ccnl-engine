"""The pay of a month with days on the duties of a higher level.

The worker keeps the level of the contract and receives either the gap
between the higher minimum and his own pay, or, where the clause says so,
the gap between the two minimums on top of his whole pay
(:class:`HigherDutiesPay`).  A period that
starts or ends inside the month splits it as a change of level does, by the
payable days of the CCNL daily quota
(:func:`~italian_payroll_engine.compensation.change.rules.segment_shares`).

The line is ordinary pay of the days it is owed for, so what the CCNL
measures on that pay holds it: the hours of overtime, the sick days and the
holidays of the period, the extra month paid while it lasts, INPS and the
TFR (art. 2120 c. 2 c.c.: every sum not occasional).
"""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, NoReturn

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.change.rules import MonthSegment, month_change
from italian_payroll_engine.compensation.proration.hourly.rules import hourly_ratio
from italian_payroll_engine.employment.duties.inputs import FEATURE
from italian_payroll_engine.employment.inputs import Apprentice
from italian_payroll_engine.errors import InvalidInputError, UnknownLevelError
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.capability.rule.services import Rule
    from italian_payroll_engine.compensation.change.rules import MonthChange
    from italian_payroll_engine.compensation.duties.models import HigherDutiesPay
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.duties.inputs import HigherDuties
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = [
    "HIGHER_DUTIES",
    "clause_in_scope",
    "clause_of",
    "duties_on",
    "duties_rules",
    "split_month",
    "terms_day",
    "with_duties",
]

#: Code of the earning that pays the difference.
HIGHER_DUTIES = "HIGHER_DUTIES"
REPLACEMENT_RETENTION = "REPLACEMENT_RETENTION"
_FIELD = "Employment.higher_duties"
_ZERO = Decimal(0)
_PAYING = frozenset({RunKind.REGULAR, RunKind.TERMINATION})


def _reject(reason: str) -> NoReturn:
    msg = f"{_FIELD}: {reason}"
    raise InvalidInputError(msg, field=_FIELD, feature=FEATURE)


def _span(request: PeriodCalculationRequest) -> tuple[date, date]:
    """Return the employed days of the month of the run.

    Returns:
        First and last of them; the whole month without a known period.
    """
    year, month = request.period_id.year, request.period_id.month
    period = request.employment_period
    span = None if period is None else period.span_in_month(year, month)
    return span or (
        date(year, month, 1),
        date(year, month, calendar.monthrange(year, month)[1]),
    )


def terms_day(request: PeriodCalculationRequest, kind: RunKind) -> date:
    """Return the day whose duties a run without stretches pays.

    Returns:
        The last employed day of the month of a run that pays it; for an
        extra month, the pay in force when it is paid, no later than that.
    """
    last = _span(request)[1]
    return last if kind in _PAYING else min(last, request.payment_date)


def duties_on(request: PeriodCalculationRequest, day: date) -> HigherDuties | None:
    """Return the higher duties the worker is on, on ``day``.

    Returns:
        The period that covers the day, ``None`` for none.
    """
    return next((d for d in request.higher_duties if d.covers(day)), None)


def _section_role(ccnl: CCNL, roles: frozenset[str] | None) -> str | None:
    """Match the declared special-section roles.

    Returns:
        The unique matching role, if any.
    """
    work = ccnl.work_rules
    matching = set(roles or ()) & work.higher_duties_by_role.keys() if work else set()
    if len(matching) > 1:
        _reject("multiple higher duties sections apply")
    return next(iter(matching), None)


def clause_of(
    ccnl: CCNL, roles: frozenset[str] | None = None
) -> HigherDutiesPay | None:
    """Select the higher-duties rule.

    Returns:
        The special-section clause, otherwise the ordinary one when present.
    """
    work = ccnl.work_rules
    if work is None:
        return None
    role = _section_role(ccnl, roles)
    return work.higher_duties if role is None else work.higher_duties_by_role[role]


def clause_in_scope(clause: HigherDutiesPay, request: PeriodCalculationRequest) -> bool:
    """Check that the worker is in the scope stated for the clause.

    Returns:
        Whether no special section covers the declared roles instead.
    """
    return clause.excluded_roles.isdisjoint(request.roles or ())


def _paid_from(clause: HigherDutiesPay | None, duty: HigherDuties) -> date:
    """Find the first day that can earn a duty premium.

    Returns:
        The start of the assignment or the day after a replacement wait.
    """
    if clause is None or duty.replaces_absent is not True:
        return duty.started_on
    return duty.started_on + timedelta(days=clause.replacement_wait_days)


def _touched(request: PeriodCalculationRequest) -> bool:
    first, last = _span(request)
    return any(
        d.started_on <= last and (d.ended_on is None or d.ended_on >= first)
        for d in request.higher_duties
    )


def duties_rules(request: PeriodCalculationRequest, ccnl: CCNL) -> tuple[Rule, ...]:
    """Return the rule a run with higher duties in its month read.

    Returns:
        The path of the clause with its provenance; ``()`` for a month
        without such duties.
    """
    clause = clause_of(ccnl, request.roles)
    retention = (
        None if ccnl.work_rules is None else ccnl.work_rules.replacement_retention
    )
    if clause is None and retention is None:
        return ()
    if not _touched(request) and not any(
        d.replaces_absent is True and d.ended_on is not None
        for d in request.higher_duties
    ):
        return ()
    name = f"ccnl/{ccnl.meta.ccnl_id}" if ccnl.ruleset is None else ccnl.ruleset.id
    rules: list[Rule] = []
    if clause is not None and _touched(request):
        role = _section_role(ccnl, request.roles)
        path = "higher_duties" if role is None else f"higher_duties_by_role.{role}"
        rules.append((f"{name}:work_rules.{path}", clause.provenance))
    if retention is not None:
        previous = _retention_candidate(request, ccnl, _span(request)[1])
        levels = {level.code: level for level in ccnl.levels}
        if (
            previous is not None
            and previous.level_code in levels
            and levels[previous.level_code].base_salary.value_at(_span(request)[1])
            > levels[request.level_code].base_salary.value_at(_span(request)[1])
        ):
            rules.append((
                f"{name}:work_rules.replacement_retention",
                retention.provenance,
            ))
    return tuple(rules)


def _with_segments(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> PeriodCalculationRequest:
    """Return ``request`` with a stretch from each day the duties change.

    Returns:
        A copy whose ``month_segments`` split where a period of higher
        duties starts and after it ends, on top of the changes of level or
        hours of the month; ``request`` itself when none falls inside the
        employed days or the run does not pay the month.
    """
    if kind not in _PAYING or not _touched(request):
        return request
    first, last = _span(request)
    clause = clause_of(ccnl, request.roles)
    days = {
        day
        for d in request.higher_duties
        for day in _duty_boundaries(d, clause)
        if day is not None and first < day <= last
    }
    segments = request.month_segments or _own_segments(request, ccnl, kind)
    starts = {s.starts_on for s in segments}
    added = (
        replace([s for s in segments if s.starts_on < day][-1], starts_on=day)
        for day in days - starts
    )
    ordered = sorted((*segments, *added), key=lambda s: s.starts_on)
    if len(ordered) == 1:
        return request
    return replace(request, month_segments=tuple(ordered))


def _duty_boundaries(
    duty: HigherDuties, clause: HigherDutiesPay | None
) -> tuple[date | None, ...]:
    """Find the points where assignment or premium eligibility changes.

    Returns:
        Assignment start, first paid date if reached, and day after its end.
    """
    end = duty.ended_on
    paid = _paid_from(clause, duty)
    return (
        duty.started_on,
        paid if end is None or paid <= end else None,
        None if end is None else end + timedelta(days=1),
    )


def split_month(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> tuple[PeriodCalculationRequest, MonthChange | None]:
    """Return the request with its stretches, and the promotion left to split it.

    Returns:
        ``request`` with a stretch from each day the higher duties change,
        and the promotion inside a month without stretches of its own.
    """
    request = _with_segments(request, ccnl, kind)
    return request, month_change(request, ccnl, kind)


def _own_segments(
    request: PeriodCalculationRequest, ccnl: CCNL, kind: RunKind
) -> tuple[MonthSegment, ...]:
    """Return the stretches of a month the request states none of.

    Returns:
        The one from the first of the month, and the one from a promotion
        inside it.
    """
    start = date(request.period_id.year, request.period_id.month, 1)
    now = MonthSegment(start, request.level_code, request.weekly_hours)
    change = month_change(request, ccnl, kind)
    if change is None:
        return (now,)
    before = replace(now, level_code=change.from_level)
    return before, replace(now, starts_on=change.starts_on)


def with_duties(
    chain: MonthlyPayChain,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    day: date,
    *,
    part_time: bool = True,
) -> MonthlyPayChain:
    """Return the pay of a month with the difference for the duties of ``day``.

    Args:
        chain: The monthly pay of the worker at the level of the contract.
        request: The request, at the level and the hours of ``day``.
        ccnl: The CCNL of the run.
        day: Day the duties are read on.
        part_time: Whether ``chain`` is at the weekly hours of the worker;
            false for one at full time.

    Returns:
        ``chain`` itself on a day without higher duties, or when it reaches
        the minimum of their level; else with one more line.  The duties are
        refused (``InvalidInputError``) for an apprentice, on a CCNL without
        the clause and at a level that is not above that of the worker.
    """
    duties = duties_on(request, day)
    if duties is None:
        return _retained_difference(chain, request, ccnl, day, part_time=part_time)
    clause = clause_of(ccnl, request.roles)
    if clause is None:
        _reject(
            "the data of this CCNL hold no clause that pays the difference from "
            "the minimum of the higher level; state the days at the higher level "
            "as EmploymentChange.level_code (CompetenceYearPlan."
            "employment_changes), back to the level of the contract on the day "
            "after the last"
        )
    if isinstance(request.contract_type, Apprentice):
        _reject("an apprentice is paid by the level of the training")
    minimum = _eligible_minimum(duties, request, ccnl, clause, day)
    if minimum is None:
        return chain
    ratio = (
        hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
        if part_time
        else Decimal(1)
    )
    if part_time:
        minimum = money(minimum * ratio)
    if clause.difference_between_minimums:
        own = next(level for level in ccnl.levels if level.code == request.level_code)
        competence = date(request.period_id.year, request.period_id.month, 1)
        paid = _minimum_with_allowances(own, competence, clause.minimum_allowances)
        if part_time:
            paid = money(
                paid
                * hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
            )
    else:
        paid = sum(
            (
                value
                for allowance, value in chain.allowances
                if allowance.code not in clause.left_out and not allowance.in_kind
            ),
            chain.base if clause.exclude_seniority else chain.base + chain.seniority,
        )
    extra = clause.premium_difference(request.level_code, duties.level_code)
    difference = max(_ZERO, minimum - paid) + money(extra * ratio)
    if difference == _ZERO:
        return chain
    line = _line(difference, duties, clause)
    return replace(chain, allowances=(*chain.allowances, (line, difference)))


def _retention_candidate(
    request: PeriodCalculationRequest, ccnl: CCNL, day: date
) -> HigherDuties | None:
    """Find the last qualifying completed replacement.

    Returns:
        The last qualifying duty or ``None``.
    """
    rule = None if ccnl.work_rules is None else ccnl.work_rules.replacement_retention
    if rule is None:
        return None
    return next(
        (
            duty
            for duty in reversed(request.higher_duties)
            if duty.replaces_absent is True
            and duty.ended_on is not None
            and duty.ended_on < day
            and SeniorityFact.since(
                duty.started_on, SenioritySource.EMPLOYER_RECORDS
            ).months_at(duty.ended_on + timedelta(days=1))
            >= rule.after_months
        ),
        None,
    )


def _retained_difference(
    chain: MonthlyPayChain,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    day: date,
    *,
    part_time: bool,
) -> MonthlyPayChain:
    """Keep the contractual share after a qualifying replacement has ended.

    Returns:
        The chain, with the retained difference when the replacement qualifies.
    """
    rule = None if ccnl.work_rules is None else ccnl.work_rules.replacement_retention
    if rule is None:
        return chain
    previous = _retention_candidate(request, ccnl, day)
    if previous is None:
        return chain
    if previous.level_code not in {level.code for level in ccnl.levels}:
        _reject(f"unknown replacement level {previous.level_code}")
    minimum = next(
        level for level in ccnl.levels if level.code == previous.level_code
    ).base_salary.value_at(day)
    own = next(level for level in ccnl.levels if level.code == request.level_code)
    difference = money((minimum - own.base_salary.value_at(day)) * rule.fraction)
    if difference <= 0:
        return chain
    if part_time:
        difference = money(
            difference
            * hourly_ratio(request.weekly_hours, request.full_time_weekly_hours)
        )
    line = Allowance(
        code=REPLACEMENT_RETENTION,
        description="retained difference after replacement",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=difference),
            )
        ),
        provenance=rule.provenance,
    )
    return replace(chain, allowances=(*chain.allowances, (line, difference)))


def _eligible_minimum(
    duties: HigherDuties,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    clause: HigherDutiesPay,
    day: date,
) -> Decimal | None:
    """Check eligibility before comparing pay, including replacement waiting.

    Returns:
        The higher minimum or ``None`` for an unpaid waiting day.
    """
    if not clause_in_scope(clause, request):
        _reject("a special section of the agreement covers this worker")
    minimum = _higher_minimum(duties, request, ccnl, clause.minimum_allowances)
    if clause.exclude_replacements and duties.replaces_absent is True:
        return None
    return None if day < _paid_from(clause, duties) else minimum


def _higher_minimum(
    duties: HigherDuties,
    request: PeriodCalculationRequest,
    ccnl: CCNL,
    minimum_allowances: frozenset[str],
) -> Decimal:
    """Return the monthly minimum of the level of the duties, at full time.

    Returns:
        The base salary of the level on the competence day of the run.

    Raises:
        UnknownLevelError: When the CCNL has no such level.
    """
    day = date(request.period_id.year, request.period_id.month, 1)
    levels = {level.code: level for level in ccnl.levels}
    higher = levels.get(duties.level_code)
    if higher is None:
        raise UnknownLevelError(duties.level_code, ccnl.meta.ccnl_id)
    minimum = higher.base_salary.value_at(day)
    if minimum <= levels[request.level_code].base_salary.value_at(day):
        _reject(
            f"level {duties.level_code} is not above level {request.level_code} of "
            "the contract; end the period where a promotion reaches the level"
        )
    return _minimum_with_allowances(higher, day, minimum_allowances)


def _minimum_with_allowances(level: Level, day: date, codes: frozenset[str]) -> Decimal:
    """Add the elements that the agreement includes in contractual minima.

    Returns:
        Tabular pay and the specified fixed allowances at the level.
    """
    return level.base_salary.value_at(day) + sum(
        (a.monthly.value_at(day) for a in level.fixed_allowances if a.code in codes),
        _ZERO,
    )


def _line(amount: Decimal, duties: HigherDuties, clause: HigherDutiesPay) -> Allowance:
    return Allowance(
        code=HIGHER_DUTIES,
        description=f"difference from the minimum of level {duties.level_code}",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=amount),
            )
        ),
        provenance=clause.provenance,
    )
