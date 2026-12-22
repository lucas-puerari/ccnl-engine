"""The hourly divisor of a normal week other than the CCNL's."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.working_time.week.long.models import LongWeekRate

__all__ = ["WeekDivisor", "overlapping"]


class WeekDivisor(BaseModel):
    """The hourly divisor of a normal week other than the one of the CCNL divisor.

    Commercio art. 211: 168 for a normal week of 40 hours, 182 for 42, 195
    for 45; the CCNL divisor is the first, this the others.  A week may
    have half hours (Distribuzione cooperativa art. 187: 167 for 38.5).
    ``categories`` restricts it to the workers of those categories (Grafica
    Parte terza art. 3: the impiegati of the third shift, 36 hours, "per
    156"); ``None`` applies it to every worker of that week.  ``pay_share``
    is the share of the monthly pay of the CCNL week the worker of this week
    is paid, on the elements of the hourly base (Laterizi art. 68: the
    discontinuous worker is paid the 40-hour pay plus "tante quote orarie
    quante sono le ore retribuibili oltre le 40", 50/40 at 50 hours);
    ``None`` keeps the pay of the CCNL week.  ``role_rate`` adds a
    maggiorazione of the hours past the CCNL week for the holders of a role
    (Laterizi art. 68: 5% for "mansioni collegate col ciclo produttivo").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weekly_hours: Decimal = Field(gt=Decimal(0))
    divisor: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance
    categories: frozenset[WorkerCategory] | None = None
    pay_share: Decimal | None = Field(default=None, gt=Decimal(1), le=Decimal(2))
    role_rate: LongWeekRate | None = None


def overlapping(divisors: tuple[WeekDivisor, ...]) -> bool:
    """Return whether two divisors of ``divisors`` reach the same worker.

    Returns:
        ``True`` when two divisors name the same week and a category both
        cover, a divisor of every category covering all.
    """
    return any(
        a.weekly_hours == b.weekly_hours
        and (
            a.categories is None
            or b.categories is None
            or bool(a.categories & b.categories)
        )
        for i, a in enumerate(divisors)
        for b in divisors[i + 1 :]
    )
