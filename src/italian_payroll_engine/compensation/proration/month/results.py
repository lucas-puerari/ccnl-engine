"""The hours of a month paid by the hour and the notices on them."""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from decimal import ROUND_DOWN, Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.proration.month.rules import WorkerWeek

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
        base_hour: The hourly base salary so cut (:meth:`priced_on`).
        whole: Hours of the whole month without an absence, holidays included.
        monthly: Codes of the allowances owed by the month and not by the hour
            (Portieri art. 118: "indennità minime mensili"): whole on the hours of
            a whole month, in proportion on fewer.
    """

    week: WorkerWeek = field(kw_only=True)
    holiday_day: Decimal = Decimal(0)
    calendar: Decimal = Decimal(0)
    stated: bool = False
    leave: bool = False
    kept: Decimal = Decimal(0)
    base_places: int | None = None
    base_hour: Decimal | None = None
    whole: Decimal = Decimal(0)
    monthly: frozenset[str] = frozenset()

    def priced_on(self, full_time: Decimal, divisor: Decimal) -> CountedHours:
        """Return these hours with the hourly base salary the CCNL prints.

        Args:
            full_time: Monthly base salary at full time, so that the cent a part
                time rounds does not move the hour.
            divisor: Hourly divisor of the CCNL.

        Returns:
            The hours with ``full_time / divisor`` cut to :attr:`base_places`;
            unchanged for a CCNL that prints no hour.
        """
        if self.base_places is None:
            return self
        unit = Decimal(1).scaleb(-self.base_places)
        hour = (full_time / divisor).quantize(unit, rounding=ROUND_DOWN)
        return replace(self, base_hour=hour)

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
                f"the CCNL pays the worker by the hour: {self.hours:.2f} hours are "
                "counted from the calendar, on a week of "
                f"{self.week.total:.2f} hours over {days}, less the holidays and the "
                "absences of the run; the ferie and the paid permits are in them; "
                "state PeriodFacts.ordinary_hours_worked for other hours"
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
        if self.monthly:
            part = min(hours / self.whole, Decimal(1))
            allowances = tuple(
                (a, money(whole * part) if a.code in self.monthly else v)
                for (a, whole), (_, v) in zip(
                    chain.allowances, paid.allowances, strict=True
                )
            )
            paid = replace(paid, allowances=allowances)
        if self.base_hour is None:
            return paid
        return replace(paid, base=money(self.base_hour * hours))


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
