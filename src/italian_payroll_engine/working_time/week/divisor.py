"""The hourly divisor of a normal week other than the CCNL's."""

from __future__ import annotations

from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.week.long.models import LongWeekRate

__all__ = ["WeekDivisor", "divisor_for", "overlapping"]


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
    ``None`` keeps the pay of the CCNL week.  ``direct_proportion`` gives the
    same share to the scatti, to the hours of the permits and to the elemento
    perequativo (Federmeccanica Sez. IV Tit. II art. 6: "ai fini di tutti gli
    istituti contrattuali si applica il principio della proporzionalità
    diretta").  ``role_rate`` adds a maggiorazione of the hours past the CCNL
    week for the holders of a role (Laterizi art. 68: 5% for "mansioni
    collegate col ciclo produttivo").  ``usual_levels`` names the levels with
    staff ordinarily on this week (FISM art. 56: the teachers of level VI, 32
    hours): a run of theirs that prices an hour without a stated week has a
    notice; it does not restrict the divisor.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weekly_hours: Decimal = Field(gt=Decimal(0))
    divisor: Decimal = Field(gt=Decimal(0))
    provenance: RuleProvenance
    categories: frozenset[WorkerCategory] | None = None
    pay_share: Decimal | None = Field(default=None, gt=Decimal(1), le=Decimal(2))
    direct_proportion: bool = False
    role_rate: LongWeekRate | None = None
    usual_levels: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _share_stated(self) -> Self:
        """Reject a direct proportion without the share it follows.

        Returns:
            The validated instance.

        Raises:
            ValueError: When ``direct_proportion`` has no ``pay_share``.
        """
        if self.direct_proportion and self.pay_share is None:
            msg = "direct_proportion needs the pay_share of the week"
            raise ValueError(msg)
        return self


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


def divisor_for(
    divisors: tuple[WeekDivisor, ...],
    hours: Decimal | None,
    category: WorkerCategory | None,
) -> WeekDivisor | None:
    """Return the divisor of a week of ``hours`` for ``category``.

    Returns:
        The divisor of ``divisors``; ``None`` when none is of that week, or
        the week is not known.
    """
    for divisor in divisors:
        covered = divisor.categories is None or category in divisor.categories
        if divisor.weekly_hours == hours and covered:
            return divisor
    return None
