"""Separate worked and paid-holiday hours in a run paid by the hour."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationIssue, CalculationStatus
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.compensation.proration.duties.models import LevelPay

__all__ = ["HOURS_UNKNOWN", "PAID_BY_THE_HOUR", "HourlyBasis"]

#: Reason of a ``base_salary`` decision paid on the ordinary hours worked.
PAID_BY_THE_HOUR = "pay_chain_paid_by_the_hour"
#: Reason of a ``base_salary`` decision paid by the hour without the hours.
HOURS_UNKNOWN = "hourly_pay_hours_unknown"
_HOURS_ISSUE = CalculationIssue(
    code=HOURS_UNKNOWN,
    capability="base_salary",
    message=(
        "the CCNL pays the worker by the ordinary hour worked, which the run "
        "does not state: the pay of the month is undetermined, the amounts "
        "shown leave it out; state PeriodFacts.ordinary_hours_worked, with the "
        "hours of each service (ContributableHours.services) where the CCNL "
        "pays a minimum per service"
    ),
    status=CalculationStatus.INCOMPLETE,
    fact="ordinary_hours_worked",
)
_ELEMENTS_NOTICE = CalculationIssue(
    code="hourly_rate_elements_unknown",
    capability="base_salary",
    message=(
        "the worker is paid by the national hourly rate of the CCNL, which "
        "applies where no territorial agreement or better condition sets "
        "another; the run pays the national rate: state the hourly amount "
        "they add as PeriodFacts.hourly_pay_elements, zero for none"
    ),
    status=CalculationStatus.PROVISIONAL,
    fact="hourly_pay_elements",
    blocks=False,
)


@dataclass(frozen=True)
class HourlyBasis:
    """Hours a run pays by the hour and what the monthly pay is divided by.

    Attributes:
        hours: Ordinary hours worked in the month, ``None`` when the run
            does not state them.
        divisor: Hourly divisor of the CCNL; for a part-time worker times
            the part-time ratio, since the chain is already reduced by it:
            the hours worked carry the part time.
        holiday_hours: Paid holiday hours, counted separately from work.
            They do not enter the contribution based on hours actually worked.
            ``None`` when the caller has not stated eligible holidays.
        rate: All-inclusive hourly amount selected by role and level, if
            any, with the hourly elements the caller states on top.
        elements_unknown: Whether the run pays a selected rate without the
            caller stating the hourly elements of a territorial agreement or
            a better condition.
        levels: Hours of ``hours`` worked on the duties of a higher level,
            paid apart at the pay of that level.
        in_cents: Allowances whose hour, with that of the base salary, is
            rounded to the cent before it is paid on the hours; ``None`` when
            the CCNL prints no hour.
    """

    hours: Decimal | None
    divisor: Decimal
    holiday_hours: Decimal | None = None
    rate: Decimal | None = None
    elements_unknown: bool = False
    levels: tuple[LevelPay, ...] = ()
    in_cents: tuple[str, ...] | None = None

    @property
    def level_hours(self) -> Decimal:
        """Hours paid at the pay of a higher level."""
        return sum((x.hours for x in self.levels), Decimal(0))

    @property
    def by_hours(self) -> bool:
        """Whether the pay follows the hours worked."""
        return True

    @property
    def by_piece(self) -> bool:
        """Whether the tariffs of the home work pay the worker, not the table."""
        return False

    @property
    def of_week(self) -> Mapping[int, Decimal] | None:
        """Hours by weekday the calendar counts the month on, if it does."""
        return None

    @property
    def day_divisor(self) -> Decimal | None:
        """What the monthly pay is divided by for one holiday, if by the week."""
        return None

    def pay_kept_in_tfr(self, chain: MonthlyPayChain) -> Decimal:  # noqa: ARG002, PLR6301
        """Return the pay of the time away the TFR counts and the run does not pay.

        Returns:
            Zero: the hours paid are all the engine knows of the month.
        """
        return Decimal(0)

    @property
    def counted_hours(self) -> Decimal | None:
        """Hours paid, holidays included, when the calendar gives them all."""
        return None

    @property
    def nothing_due(self) -> bool:
        """Whether the caller states a month without any pay due."""
        return False

    @property
    def missing(self) -> bool:
        """Whether the hours are not stated."""
        return self.hours is None

    @property
    def reason(self) -> str:
        """Reason of the ``base_salary`` decision."""
        return HOURS_UNKNOWN if self.missing else PAID_BY_THE_HOUR

    def inputs(self) -> dict[str, Decimal | str]:
        """Return the decision inputs of the run.

        Returns:
            The hours worked, the divisor, the paid holiday hours and the
            hours at each higher level.
        """
        inputs: dict[str, Decimal | str] = {
            "ordinary_hours_worked": "none" if self.hours is None else self.hours,
            "hourly_divisor": self.divisor,
        }
        if self.holiday_hours is not None:
            inputs["paid_holiday_hours"] = self.holiday_hours
        for level in self.levels:
            inputs[f"hours_at_level_{level.level_code}"] = level.hours
        return inputs

    def issue(self) -> CalculationIssue | None:
        """Return the issue of the hours or of the elements not stated.

        Returns:
            An incomplete missing-fact issue without the hours, a notice
            without the elements of a selected rate, ``None`` otherwise.
        """
        if self.missing:
            return _HOURS_ISSUE
        return _ELEMENTS_NOTICE if self.elements_unknown else None

    def recurring(self, chain: MonthlyPayChain) -> MonthlyPayChain:  # noqa: PLR6301
        """Return the pay the months to come are expected to have.

        Returns:
            ``chain``, the pay of a month wholly worked.
        """
        return chain

    def apply(self, chain: MonthlyPayChain) -> MonthlyPayChain:
        """Return the chain paid on the hours worked.

        Returns:
            Every component times ``hours / divisor``, rounded once, or its
            printed hour times the hours; a zero chain without the hours.  Paid
            holiday hours are added separately to the hours worked before the
            divisor.  The hours of :attr:`levels` are left out:
            :meth:`LevelPay.added_to` pays them.
        """
        if self.hours is None:
            return chain.scaled(Decimal(0))
        if self.rate is not None:
            return MonthlyPayChain(
                base=money(self.rate * self.hours),
                seniority=Decimal(0),
                allowances=(),
                limitations=chain.limitations,
                seniority_excluded_from=chain.seniority_excluded_from,
            )
        return chain.prorated(
            self.hours - self.level_hours + (self.holiday_hours or Decimal(0)),
            self.divisor,
            in_cents=self.in_cents,
        )
