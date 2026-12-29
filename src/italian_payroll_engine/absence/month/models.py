"""What an unpaid absence deducts once the whole month is considered."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

__all__ = ["MonthDeduction"]


@dataclass(frozen=True)
class MonthDeduction:
    """The deduction of one unpaid absence, given the others of its month.

    Attributes:
        amount: Amount deducted, positive; ``None`` when the quota of the
            CCNL holds as it is and only ``notice`` is added.
        whole_month: Whether the absences without pay cover every employed
            day of the month.
        month_pay: Pay of the month the absences reduce, for a limit on the
            quotas the part of it they divide.
        in_kind: Monthly value of the benefits in kind (board and lodging)
            that ``amount`` leaves unpaid: no cash, but part of the TFR base.
        days_left: Payable days of the month no absence covers, a part of a day
            when the hours are deducted.
        notice: Notice on the days or hours stated, on one absence of the run.
        outside_tfr: Part of ``amount`` the TFR base never had, set for a
            month without pay: the deduction does not take it off that base.
        rest: Whether other suspensions of the month deduct the rest of it.
    """

    amount: Decimal | None
    whole_month: bool
    month_pay: Decimal
    days_left: Decimal | int
    in_kind: Decimal = Decimal(0)
    notice: CalculationIssue | None = None
    outside_tfr: Decimal = Decimal(0)
    rest: bool = False
