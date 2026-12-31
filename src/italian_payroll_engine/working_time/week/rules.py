"""The hourly divisor of the normal week of the employment.

A CCNL may set one divisor for each normal week of its staff (Commercio and
Terziario Confesercenti art. 211, DMO art. 194: "168, per il personale la
cui durata normale di lavoro è di 40 ore settimanali; 182, [...] di 42 ore;
195, [...] di 45 ore").  The hourly quota of the retribuzione, "sia normale
che di fatto", is then the monthly pay over the divisor of the worker's
normal week: :func:`with_week_divisor` swaps it into the CCNL of the run,
so the overtime, the supplements, the permits and the absences read the
same divisor; a week with a ``pay_share`` also pays the minimo and the
allowances of the hourly base in that share (Laterizi art. 68), so the
hourly quota stays the CCNL's and the 13th, the ferie and the holidays read
the pay of the worker's own week, and its overtime the bands of a longer
week (:func:`long_week_bands`).  A level with a divisor of its own
(Edilizia ANCE art. 11: the operai discontinui of the art. 6 tables b)
and c), "1/208 dell'ex indennità di contingenza mensile") takes the place
of the CCNL divisor in the same way (:func:`with_level_divisor`).

A CCNL may also set the daily divisor by the working days of the full-time
week (Pulizia artigianato art. 34: 22 "nel caso di settimana corta", 26
"su sei giorni"): :func:`with_week_days` swaps the absence method, the
divisor of the holiday clause and the ferie days of a year (Studi art. 99:
22 or 26) for the days stated, so the absences, the proration, a change of
level, the sick days, the holidays and the leave accrual read the same.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Protocol

from italian_payroll_engine.leave.permit.models import PermitHours
from italian_payroll_engine.working_time.week.divisor.rules import divisor_for
from italian_payroll_engine.working_time.week.long.models import LONG_WEEK_RATE
from italian_payroll_engine.working_time.week.long.rules import (
    long_week_bands,
    with_role_rate,
)
from italian_payroll_engine.working_time.week.proportion.rules import (
    proportional_changes,
    proportional_permits,
    scaled,
)

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL, CCNLWorkRules
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.employment.category.models import WorkerCategory
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.leave.models import LeaveRules
    from italian_payroll_engine.working_time.models import TimeSupplements

__all__ = ["with_level_divisor", "with_week_days", "with_week_divisor"]


class _OfDays(Protocol):
    """A rule of the CCNL for a full-time week of ``days`` working days."""

    @property
    def days(self) -> int: ...


def _level_week(supplements: TimeSupplements, code: str | None) -> Decimal | None:
    """Return the week the CCNL sets for the level ``code`` apart.

    Returns:
        The hours, ``None`` for a level on the week of the CCNL.
    """
    normal = supplements.normal_week
    return None if normal is None or code is None else normal.level_hours.get(code)


def with_week_divisor(
    ccnl: CCNL,
    full_time: WeeklyHours | None,
    category: WorkerCategory | None = None,
    level_code: str | None = None,
) -> CCNL:
    """Return ``ccnl`` with the hourly divisor of the full-time week.

    Args:
        ccnl: The CCNL of the run.
        full_time: ``Employment.full_time_weekly_hours``, the normal week of
            the employment; ``None`` when not stated.
        category: The worker's category, for a divisor of some categories.
        level_code: The worker's level, whose own week
            (``NormalWeek.level_hours``) holds when none is stated.

    Returns:
        ``ccnl`` whose ``parameters.hourly_divisor`` is, in every period
        with a divisor, the one the CCNL sets for that week, and whose
        ``hourly_divisor_weekly_hours`` is that week; ``ccnl`` unchanged
        without a week, stated or of the level, or a divisor for it.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    if rules is None or supplements is None:
        return ccnl
    hours = _level_week(supplements, level_code)
    if full_time is not None:
        hours = full_time.value
    week = divisor_for(supplements.week_divisors, hours, category)
    if week is None:
        return ccnl
    params = ccnl.parameters
    periods = tuple(
        p
        if p.value is None
        else p.model_copy(update={"value": week.divisor, "provenance": week.provenance})
        for p in params.hourly_divisor.periods
    )
    divisor = params.hourly_divisor.model_copy(update={"periods": periods})
    share = week.pay_share
    supplements = supplements.model_copy(
        update={
            "hourly_divisor_weekly_hours": week.weekly_hours,
            "overtime_bands": supplements.overtime_bands
            if share is None
            else long_week_bands(
                supplements.overtime_bands, supplements.long_week_overtime_bands
            ),
        }
    )
    excluded = frozenset(supplements.hourly_base_excluded)
    levels = ccnl.levels
    if share is not None:
        levels = tuple(_long_week(level, share, excluded) for level in levels)
    if share is not None and week.role_rate is not None:
        levels = tuple(with_role_rate(lv, week.role_rate, share) for lv in levels)
        base_excluded = (*supplements.hourly_base_excluded, LONG_WEEK_RATE)
        supplements = supplements.model_copy(
            update={"hourly_base_excluded": base_excluded}
        )
    changes: dict[str, object] = {"hourly_divisor": divisor}
    leave = rules.leave_rules
    if share is not None and week.direct_proportion:
        changes.update(proportional_changes(params, share))
        leave = None if leave is None else proportional_permits(leave, share)
    return ccnl.model_copy(
        update={
            "parameters": params.model_copy(update=changes),
            "work_rules": rules.model_copy(
                update={"time_supplements": supplements, "leave_rules": leave}
            ),
            "levels": levels,
        }
    )


def _long_week(level: Level, share: Decimal, excluded: frozenset[str]) -> Level:
    """Return ``level`` paid ``share`` of its minimo and hourly-base allowances.

    Returns:
        The level whose base salary and fixed allowances, but those the
        hourly base leaves out, are times ``share``.
    """
    allowances = tuple(
        a
        if a.code in excluded
        else a.model_copy(update={"monthly": scaled(a.monthly, share)})
        for a in level.fixed_allowances
    )
    return level.model_copy(
        update={
            "base_salary": scaled(level.base_salary, share),
            "fixed_allowances": allowances,
        }
    )


def with_week_days(ccnl: CCNL, days: int | None) -> CCNL:
    """Return ``ccnl`` with the daily divisors of a full-time week of ``days``.

    Args:
        ccnl: The CCNL of the run.
        days: ``Employment.full_time_week_days``; ``None`` when not stated.

    Returns:
        ``ccnl`` whose absence method (with its provenance), holiday
        clause divisor and ferie days are the ones the CCNL sets for
        ``days``; ``ccnl``
        unchanged without a stated week or a divisor of the CCNL for it.
    """
    rules = ccnl.work_rules
    if rules is None or days is None:
        return ccnl
    update = _week_days_update(rules, days)
    if not update:
        return ccnl
    return ccnl.model_copy(update={"work_rules": rules.model_copy(update=update)})


def _week_days_update(rules: CCNLWorkRules, days: int) -> dict[str, object]:
    """Return the work rules ``days`` replaces, by field name.

    Returns:
        The absence rules, holiday clause and leave rules, those by category
        and by level too, as the CCNL sets them for ``days``; only those it sets.
    """
    update: dict[str, object] = {}
    absence = rules.absence_rules
    if (
        absence is not None
        and (method := _of_days(absence.week_days_methods, days)) is not None
    ):
        update["absence_rules"] = absence.model_copy(
            update={
                "daily_divisor_method": method.method,
                "provenance": method.provenance,
            }
        )
    clause = rules.sunday_holidays
    if (
        clause is not None
        and (divisor := _of_days(clause.week_days_divisors, days)) is not None
    ):
        update["sunday_holidays"] = clause.model_copy(
            update={"divisor": divisor.divisor}
        )
    leave = rules.leave_rules
    if leave is not None and (week := _leave_of_days(leave, days)) is not leave:
        update["leave_rules"] = week
    for field in ("leave_rules_by_category", "leave_rules_by_level"):
        kinds = getattr(rules, field)
        weeks = {k: _leave_of_days(kind, days) for k, kind in kinds.items()}
        if weeks != kinds:
            update[field] = weeks
    return update


def _leave_of_days(leave: LeaveRules, days: int) -> LeaveRules:
    """Return ``leave`` with the ferie days, divisor and permits of a week.

    Returns:
        ``leave`` whose ``default_annual_days`` and seniority tiers are those
        of the week, whose
        termination divisor is the week's when ``ferie`` sets one, and whose
        permit buckets named by ``ferie`` take the hours of the week;
        ``leave`` itself when it sets nothing for ``days``.
    """
    ferie = _of_days(leave.week_days_annual_days, days)
    if ferie is None:
        return leave
    termination = leave.termination
    if termination is not None and ferie.ferie_divisor is not None:
        termination = termination.model_copy(
            update={"ferie_divisor": ferie.ferie_divisor}
        )
    hours = {p.bucket: p for p in ferie.permit_hours}
    permits = tuple(
        permit
        if permit.bucket not in hours
        else permit.model_copy(
            update={
                "annual_hours": (PermitHours(hours=hours[permit.bucket].hours),),
                "provenance": hours[permit.bucket].provenance,
            }
        )
        for permit in leave.permits
    )
    return leave.model_copy(
        update={
            "default_annual_days": ferie.annual_days,
            "entitlement_tiers": ferie.entitlement_tiers,
            "termination": termination,
            "permits": permits,
        }
    )


def _of_days[T: _OfDays](items: tuple[T, ...], days: int) -> T | None:
    """Return the item of ``items`` for a week of ``days``.

    Returns:
        The first item whose ``days`` is ``days``, ``None`` if none.
    """
    return next((item for item in items if item.days == days), None)


def with_level_divisor(
    ccnl: CCNL, level_code: str | None, category: WorkerCategory | None = None
) -> CCNL:
    """Return ``ccnl`` with the hourly divisor of the worker's level or category.

    Returns:
        ``ccnl`` whose ``parameters.hourly_divisor`` is the level's own, when
        the level sets one, else the category's own (Grafica Parte terza
        art. 3: the impiegati "per 170"), the stated category else the
        level's; ``ccnl`` unchanged otherwise.
    """
    level = next((lv for lv in ccnl.levels if lv.code == level_code), None)
    params = ccnl.parameters
    if category is None and level is not None:
        category = level.category
    if level is not None and level.hourly_divisor is not None:
        divisor = level.hourly_divisor
    elif category is not None and category in params.hourly_divisor_by_category:
        divisor = params.hourly_divisor_by_category[category]
    else:
        return ccnl
    params = params.model_copy(update={"hourly_divisor": divisor})
    return ccnl.model_copy(update={"parameters": params})
