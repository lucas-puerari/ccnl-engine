"""The pay of a worker whose role has a longer normal week."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ccnl_engine.errors import InvalidInputError
from ccnl_engine.working_time.week.long.rules import long_week_bands
from ccnl_engine.working_time.week.proportion.rules import (
    proportional_increments,
    scaled,
)

if TYPE_CHECKING:
    from collections.abc import Collection

    from ccnl_engine.agreement.facade import CCNL
    from ccnl_engine.employment.fact.inputs import WeeklyHours
    from ccnl_engine.working_time.week.role.models import RoleWeek

__all__ = ["role_week_of", "with_role_week"]


def role_week_of(ccnl: CCNL) -> RoleWeek | None:
    """Return the longer week ``ccnl`` pays a role by its hours.

    Returns:
        The clause, ``None`` without one.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    return None if supplements is None else supplements.role_week


def _check_held(week: RoleWeek, subsector: str | None) -> None:
    """Refuse the role in a sub-sector whose clause is in a text not held.

    Raises:
        InvalidInputError: With the name of the text.
    """
    text = week.elsewhere.get(subsector or "")
    if text is not None:
        msg = f"the {week.role!r} workers of {subsector!r} are under {text}, which "
        msg += "no source of this CCNL prints: their week and rates are not known"
        raise InvalidInputError(
            msg, field="Employment.roles", feature="worker_category"
        )


def with_role_week(
    ccnl: CCNL,
    full_time: WeeklyHours | None,
    roles: Collection[str],
    subsector: str | None = None,
) -> CCNL:
    """Return ``ccnl`` with the pay of the longer week of a held role.

    The minimo, the scatti and the hourly divisor follow the hours, so an hour
    is worth the same and the 13th, the ferie and the holidays read the pay of
    the worker's own week.  The other elements stay: the hourly quota of the
    clause has none of them.  The overtime has the bands of a longer week.

    Returns:
        ``ccnl`` for that week; ``ccnl`` itself without a rule, for who does
        not hold the role, or whose week is not stated or not a longer one.
        The role is refused in a sub-sector whose clause is not held.
    """
    week = role_week_of(ccnl)
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    if rules is None or supplements is None or week is None or week.role not in roles:
        return ccnl
    _check_held(week, subsector)
    share = None if full_time is None else week.share(full_time.value)
    if full_time is None or share is None:
        return ccnl
    params = ccnl.parameters
    divisor = params.hourly_divisor
    periods = tuple(
        p
        if p.value is None
        else p.model_copy(
            update={"value": p.value * share, "provenance": week.provenance}
        )
        for p in divisor.periods
    )
    supplements = supplements.model_copy(
        update={
            "hourly_divisor_weekly_hours": full_time.value,
            "overtime_bands": long_week_bands(
                supplements.overtime_bands, supplements.long_week_overtime_bands
            ),
        }
    )
    return ccnl.model_copy(
        update={
            "parameters": params.model_copy(
                update={
                    "hourly_divisor": divisor.model_copy(update={"periods": periods}),
                    "seniority_increments": proportional_increments(
                        params.seniority_increments, share
                    ),
                }
            ),
            "work_rules": rules.model_copy(update={"time_supplements": supplements}),
            "levels": tuple(
                level.model_copy(
                    update={"base_salary": scaled(level.base_salary, share)}
                )
                for level in ccnl.levels
            ),
        }
    )
