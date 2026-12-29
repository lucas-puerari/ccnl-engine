"""The piecework of a pay period, as the caller states it."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING, Literal

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.validators import (
    require_choice,
    require_date,
    require_decimal,
)

if TYPE_CHECKING:
    from datetime import date

__all__ = ["FEATURE", "PieceworkEvent"]

#: Capability of the piecework.
FEATURE = "piecework"
_NAME = "PieceworkEvent"
_GUARANTEES = ("settling", "long_settling", "indirect_work", "average", "shift_break")
#: Hours of a month of 31 days: no event of a month can exceed them.
_HOURS_IN_A_MONTH = Decimal(31 * 24)


@dataclass(frozen=True)
class PieceworkEvent:
    """Hours of a pay period worked by piecework, and what they yielded.

    The profit (utile di cottimo) is paid on top of the monthly pay, which
    holds the paga base of the same hours; the run tops it up to the minimum
    of the CCNL.  One event holds the settled tariffs of the period, whatever
    each yields; each tariff still settling is an event of its own, as its
    result offsets no other (Federmeccanica art. 2 points 17 and 18).  A
    job counted at its end (points 19 and 20) has an advance in each period,
    stated as the profit of an event of that period, and one event at the
    end, or when the worker leaves, with the hours and the profit of the whole
    job and ``already_paid``.  A
    worker whose own fault keeps the profit under the minimum is not topped
    up: state the profit as a ``BonusEvent`` of kind ``"commission"``.

    Attributes:
        event_date: A day of the pay period.
        hours: Hours worked by piecework, without the interruptions that do
            not depend on the worker; above 0 and at most 744,
            but for a job counted at its end.
        profit: Gross profit of those hours over the paga base; 0 for none.
        guarantee: Kind of hours a CCNL pays at least a share of an average:
            ``"settling"`` for a tariff in its settling period,
            ``"long_settling"`` for the time past two months of it,
            ``"indirect_work"`` for the steel crew that stops the production
            for the works of art. 7 (Federmeccanica), ``"average"`` for hours
            not worked by piecework that hold the average whole, as those of
            ferie or of work by the hour in a trasferta (Titolo III art. 10,
            Titolo I art. 7); ``"shift_break"`` for profit on a paid break
            between piecework shifts; ``None`` for a settled tariff.
        average_profit: Average hourly profit the share is of: of the quarter
            before the change for a settling tariff, of the current period at
            the place left for the indirect work, of the quarter before the
            ferie or the trasferta for ``"average"``.  Stated with ``guarantee``
            only.
        already_paid: What the advances of a job counted at its end paid in
            the earlier periods, their top-ups included; 0 when it had none,
            ``None`` for the work of the period alone.  It is taken off what
            is due for the whole job; an excess stays with the worker, with
            a notice.

    Raises:
        InvalidInputError: When a field is not of its type or out of range,
            or ``guarantee`` and ``average_profit`` are not stated together.
    """

    event_date: date
    hours: Decimal
    profit: Decimal
    guarantee: (
        Literal["settling", "long_settling", "indirect_work", "average", "shift_break"]
        | None
    ) = None
    average_profit: Decimal | None = None
    already_paid: Decimal | None = None

    def __post_init__(self) -> None:  # noqa: D105
        require_date(self.event_date, f"{_NAME}.event_date", feature=FEATURE)
        require_decimal(
            self.hours,
            f"{_NAME}.hours",
            feature=FEATURE,
            positive=True,
            maximum=None if self.already_paid is not None else _HOURS_IN_A_MONTH,
        )
        require_decimal(
            self.profit, f"{_NAME}.profit", feature=FEATURE, minimum=Decimal(0)
        )
        require_decimal(
            self.average_profit,
            f"{_NAME}.average_profit",
            feature=FEATURE,
            minimum=Decimal(0),
            optional=True,
        )
        require_decimal(
            self.already_paid,
            f"{_NAME}.already_paid",
            feature=FEATURE,
            minimum=Decimal(0),
            optional=True,
        )
        if self.guarantee is not None:
            require_choice(
                self.guarantee, _GUARANTEES, f"{_NAME}.guarantee", feature=FEATURE
            )
        if (self.guarantee is None) != (self.average_profit is None):
            msg = "a guaranteed share needs its kind and the average profit"
            raise InvalidInputError(
                msg, field=f"{_NAME}.average_profit", feature=FEATURE
            )
