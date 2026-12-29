"""Pay the tasks entrusted to the worker as allowances of the level."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.compensation.task.models import (
        TaskAllowance,
        TaskAllowances,
    )
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

__all__ = ["defaulted_tasks", "tasks_of", "with_assigned_tasks"]

_FIELD = "Employment.assigned_tasks"
_FEATURE = "base_salary"
_ONE = Decimal(1)
_MONTHS = 12


def tasks_of(ccnl: CCNL, level_code: str, day: date) -> tuple[TaskAllowance, ...]:
    """Return the tasks the CCNL pays at a level on ``day``.

    Returns:
        The tasks with a price at the level, none before the tables or on a
        CCNL without them.
    """
    allowances = ccnl.parameters.task_allowances
    if allowances is None or day < allowances.valid_from:
        return ()
    return tuple(t for t in allowances.tasks if t.price(level_code) is not None)


def defaulted_tasks(
    request: PeriodCalculationRequest, tasks: tuple[TaskAllowance, ...]
) -> tuple[TaskAllowance, ...]:
    """Return the tasks a full-time worker is owed without stating them.

    Returns:
        Those the CCNL makes part of the full-time contract
        (``full_time_default``) and the caller does not name; none of a part
        time.  Hours not stated, or without their full time, are a full time,
        as they are for the pay of the month.
    """
    hours, full = request.weekly_hours, request.full_time_weekly_hours
    if hours is not None and full is not None and hours.value < full.value:
        return ()
    stated = request.assigned_tasks or {}
    return tuple(t for t in tasks if t.full_time_default and t.code not in stated)


def with_assigned_tasks(
    ccnl: CCNL, request: PeriodCalculationRequest, day: date
) -> CCNL:
    """Return the CCNL with the tasks of the worker among its allowances.

    Every level with a price of the task pays it at its own price, so a
    month split by a promotion pays each level's.  A stated task the CCNL
    does not pay at the level, or units it does not admit, are refused with
    :class:`~italian_payroll_engine.errors.InvalidInputError`.

    Returns:
        ``ccnl`` unchanged when no task is stated or owed by default; else a
        copy whose levels pay the tasks as fixed allowances.
    """
    tasks = tasks_of(ccnl, request.level_code, day)
    stated = request.assigned_tasks or {}
    _check(ccnl, request.level_code, tasks, stated)
    units = {t.code: _ONE for t in defaulted_tasks(request, tasks)}
    units |= {code: n for code, n in stated.items() if n}
    allowances = ccnl.parameters.task_allowances
    if not units or allowances is None:
        return ccnl
    levels = tuple(_with(level, allowances, units) for level in ccnl.levels)
    return ccnl.model_copy(update={"levels": levels})


def _check(
    ccnl: CCNL,
    level_code: str,
    tasks: tuple[TaskAllowance, ...],
    stated: Mapping[str, Decimal],
) -> None:
    """Check each stated task is one the CCNL pays the worker.

    Raises:
        InvalidInputError: When a code has no price at the level, its units
            are not whole or above the most the CCNL admits, or two tasks
            exclude each other.
    """
    by_code = {t.code: t for t in tasks}
    ccnl_id = ccnl.meta.ccnl_id
    groups: dict[str, str] = {}
    for code, units in stated.items():
        task = by_code.get(code)
        if task is None:
            offered = ", ".join(sorted(by_code)) or "none"
            msg = f"{ccnl_id} pays no task {code!r} at level {level_code} ({offered})"
        elif why := _refused(task, units):
            msg = f"{_FIELD}[{code!r}] is {units}: {why}"
        elif units and task.group and (other := groups.get(task.group)):
            msg = f"{_FIELD} names {other!r} and {code!r}, which exclude each other"
        else:
            if units and task.group:
                groups[task.group] = code
            continue
        raise InvalidInputError(msg, field=_FIELD, feature=_FEATURE, ruleset=ccnl_id)


def _refused(task: TaskAllowance, units: Decimal) -> str | None:
    if task.maximum is not None and units > task.maximum:
        return f"the CCNL admits {task.maximum} at most"
    if units % 1 and not task.divisible and task.step == 1:
        return "the units are whole"
    return None


def _with(
    level: Level, allowances: TaskAllowances, units: Mapping[str, Decimal]
) -> Level:
    lines = []
    for task in allowances.tasks:
        price = task.price(level.code)
        if price is None or task.code not in units:
            continue
        monthly = money(price.amount(task.count(units[task.code])))
        if monthly:
            lines.append(_line(task, monthly, allowances))
    if not lines:
        return level
    update = {"fixed_allowances": (*level.fixed_allowances, *lines)}
    return level.model_copy(update=update)


def _line(
    task: TaskAllowance, monthly: Decimal, allowances: TaskAllowances
) -> Allowance:
    """Return the allowance of a task.

    An apprentice is paid it whole: the percentage of the apprenticeship is
    of the salary alone.

    Returns:
        A monthly allowance whose TFR inclusion follows the signed task rule.
    """
    return Allowance(
        code=task.code,
        description=task.description,
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=date.min, valid_until=None, value=monthly),
            )
        ),
        months_per_year=None if task.extra_months else _MONTHS,
        apprenticeship_pct_relevant=False,
        part_time_proportionable=task.part_time_proportionable,
        absence_relevant=task.absence_relevant,
        tfr_relevant=task.tfr_relevant,
        provenance=allowances.provenance,
    )
