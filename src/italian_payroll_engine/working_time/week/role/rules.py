"""The pay of a worker whose role has a longer normal week."""

from __future__ import annotations

from typing import TYPE_CHECKING

from italian_payroll_engine.working_time.week.long.rules import long_week_bands
from italian_payroll_engine.working_time.week.proportion.rules import (
    proportional_increments,
    scaled,
)

if TYPE_CHECKING:
    from collections.abc import Collection
    from decimal import Decimal

    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.employment.fact.inputs import WeeklyHours
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.week.role.models import RoleWeek

__all__ = ["role_week_of", "with_role_week"]


def role_week_of(ccnl: CCNL) -> RoleWeek | None:
    """Return the longer week ``ccnl`` pays a role by its hours.

    Returns:
        The clause, ``None`` without one.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    return None if supplements is None else supplements.role_week


def _sooner(
    bands: tuple[OvertimeBand, ...], band_from: dict[Decimal, Decimal]
) -> tuple[OvertimeBand, ...]:
    """Return ``bands`` with those of ``band_from`` beginning from its hours.

    Returns:
        The bands, one with no weekly hours or none of those left as it is.
    """

    def moved(band: OvertimeBand) -> OvertimeBand:
        hours = band.hour_threshold_per_week
        start = None if hours is None else band_from.get(hours)
        if start is None:
            return band
        return band.model_copy(
            update={
                "hour_threshold_per_week": start,
                "description": f"{band.description} (from {start} in this sub-sector)",
            }
        )

    return tuple(moved(band) for band in bands)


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
    clause has none of them.  The overtime has the bands of a longer week, which
    begin sooner for the shorter ones of a sub-sector (``RoleWeek.lower``).

    Returns:
        ``ccnl`` for that week; ``ccnl`` itself without a rule, for who does
        not hold the role, or whose week is not stated or not a longer one.
    """
    rules = ccnl.work_rules
    supplements = None if rules is None else rules.time_supplements
    if rules is None or supplements is None:
        return ccnl
    week = next(
        (candidate for candidate in supplements.role_weeks if candidate.role in roles),
        None,
    )
    if week is None:
        week = role_week_of(ccnl)
    if week is None or not ({week.role, week.resident_role} & set(roles)):
        return ccnl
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
    bands = long_week_bands(
        supplements.overtime_bands, supplements.long_week_overtime_bands
    )
    sooner = week.band_from(full_time.value, subsector)
    supplements = supplements.model_copy(
        update={
            "hourly_divisor_weekly_hours": full_time.value,
            "overtime_bands": _sooner(bands, sooner),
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
