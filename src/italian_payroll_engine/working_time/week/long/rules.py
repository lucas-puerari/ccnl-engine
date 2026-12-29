"""The overtime bands of a normal week longer than the CCNL's.

Laterizi art. 68 (CCNL 12 February 2020, PDF pp. 70-71): the discontinuous
worker, whose normal week reaches 50 hours, is paid "con la maggiorazione
del 27%" for the hours "oltre le 50 e fino alle 60 settimanali" and of 30%
beyond 60, in place of the 27% to 48 hours and 30% beyond of art. 67.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.working_time.week.long.models import LONG_WEEK_RATE

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.models import Level
    from italian_payroll_engine.working_time.models import OvertimeBand
    from italian_payroll_engine.working_time.week.long.models import LongWeekRate

__all__ = ["long_week_bands", "with_role_rate"]


def long_week_bands(
    bands: tuple[OvertimeBand, ...], long_week: tuple[OvertimeBand, ...]
) -> tuple[OvertimeBand, ...]:
    """Return ``bands`` with those of a longer week in place of theirs.

    Returns:
        The bands no band of ``long_week`` replaces, sharing a work kind and
        a category with it (a band of no category has every one), followed
        by ``long_week``.
    """

    def replaced(band: OvertimeBand) -> bool:
        return any(
            set(band.applies_to_kinds) & set(other.applies_to_kinds)
            and (
                not band.categories
                or not other.categories
                or bool(set(band.categories) & set(other.categories))
            )
            for other in long_week
        )

    return (*(b for b in bands if not replaced(b)), *long_week)


def with_role_rate(level: Level, rate: LongWeekRate, share: Decimal) -> Level:
    """Return ``level`` with the allowance of ``rate`` for a week of ``share``.

    The level's minimo is already ``share`` times the CCNL week's, so the
    allowance is ``rate`` times the hours past the CCNL week over the hours
    of the week: rate x (share - 1) / share of the minimo and ``allowances``.

    Returns:
        ``level`` with the allowance :data:`LONG_WEEK_RATE` restricted to
        ``rate.role``.
    """
    since = min(p.valid_from for p in level.base_salary.periods)
    allowance = Allowance(
        code=LONG_WEEK_RATE,
        description=f"Maggiorazione delle ore oltre la settimana ({rate.role})",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(valid_from=since, valid_until=None, value=Decimal(0)),
            )
        ),
        role=rate.role,
        percentage_rate=rate.rate * (share - 1) / share,
        percentage_base_allowances=rate.allowances,
        percentage_include_individual=False,
        provenance=rate.provenance,
    )
    allowances = (*level.fixed_allowances, allowance)
    return level.model_copy(update={"fixed_allowances": allowances})
