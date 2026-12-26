"""The hours of a month paid by the hour and the notices on them."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from ccnl_engine.compensation.proration.hourly import HourlyBasis
from ccnl_engine.decision.models import CalculationIssue, CalculationStatus
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ccnl_engine.compensation.element.types import MonthlyPayChain
    from ccnl_engine.compensation.proration.month.rules import WorkerWeek

__all__ = ["HOURS_COUNTED", "LEAVE_IN_HOURS", "CountedHours"]

#: Notice of the hours of a month counted from the calendar.
HOURS_COUNTED = "hourly_pay_hours_counted"
#: Notice of a leave in a month whose hours the caller states.
LEAVE_IN_HOURS = "hourly_pay_leave_in_stated_hours"


@dataclass(frozen=True)
class CountedHours(HourlyBasis):
    """Hours to pay of a month whose ferie and paid permits are among them.

    Attributes:
        week: The week of the worker.
        holiday_day: Hours one holiday is paid.
        calendar: Hours the calendar gives, the holidays left out.
        stated: Whether the caller states :attr:`hours`.
        leave: Whether the run holds a leave the worker took.
        kept: Hours of the time away whose pay the TFR keeps, the shares of the
            holidays in it included.
        base_places: Decimal places the hourly base salary is cut to.
    """

    week: WorkerWeek = field(kw_only=True)
    holiday_day: Decimal = Decimal(0)
    calendar: Decimal = Decimal(0)
    stated: bool = False
    leave: bool = False
    kept: Decimal = Decimal(0)
    base_places: int | None = None

    @property
    def of_week(self) -> Mapping[int, Decimal]:
        """Hours by weekday the calendar counts the month on."""
        return self.week.hours

    @property
    def day_divisor(self) -> Decimal:
        """What the monthly pay is divided by for one holiday."""
        return self.divisor / self.holiday_day

    @property
    def paid_hours(self) -> Decimal:
        """Hours the run pays, those of the holidays included."""
        return present(self.hours) + present(self.holiday_hours)

    @property
    def counted_hours(self) -> Decimal | None:
        """Hours paid, holidays included, unless fewer than those of the week."""
        short = present(self.hours) < self.calendar
        return None if short else self.paid_hours

    def issue(self) -> CalculationIssue | None:
        """Return the notice on the hours of the month.

        Returns:
            How the hours were counted; for stated hours, that the leave of the
            run has to be in them; ``None`` for stated hours without a leave.
        """
        if self.stated:
            return _LEAVE_NOTICE if self.leave else None
        days = f"{len(self.week.hours)} days"
        if not self.week.stated:
            days += ", not stated"
        return CalculationIssue(
            code=HOURS_COUNTED,
            capability="base_salary",
            message=(
                f"the CCNL pays the worker by the hour: {self.hours} hours are "
                f"counted from the calendar, on a week of {self.week.total} hours over "
                f"{days}, less the holidays and the absences of the run; the ferie "
                "and the paid permits are in them; state "
                "PeriodFacts.ordinary_hours_worked for other hours"
            ),
            status=CalculationStatus.PROVISIONAL,
            fact="ordinary_hours_worked",
            blocks=False,
        )

    def apply(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return the chain paid on the hours of the month and of its holidays.

        Returns:
            Every component times ``paid_hours / divisor``, rounded once; the
            base salary at its printed hourly value when the CCNL prints one.
        """
        return self._on(chain, self.paid_hours)

    def pay_kept_in_tfr(self, chain: MonthlyPayChain) -> Decimal:
        """Return the pay of the time away the TFR counts and the run does not pay.

        Returns:
            The pay of :attr:`kept` hours, the allowances out of the TFR left out.
        """
        away = self._on(chain, self.kept)
        total = away.base + away.seniority + away.allowances_total
        return total - away.tfr_excluded_total

    def _on(self, chain: MonthlyPayChain, hours: Decimal) -> MonthlyPayChain:
        paid = chain.prorated(hours, self.divisor)
        if self.base_places is None:
            return paid
        unit = Decimal(1).scaleb(-self.base_places)
        hour = (chain.base / self.divisor).quantize(unit, rounding=ROUND_DOWN)
        return replace(paid, base=money(hour * hours))


_LEAVE_NOTICE = CalculationIssue(
    code=LEAVE_IN_HOURS,
    capability="base_salary",
    message=(
        "the run states the hours to pay and a leave: the ferie and the paid "
        "permits are paid only when their hours are in "
        "PeriodFacts.ordinary_hours_worked, as this CCNL pays them"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="ordinary_hours_worked",
    blocks=False,
)
