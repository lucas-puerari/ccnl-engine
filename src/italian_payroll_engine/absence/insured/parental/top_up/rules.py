"""CCNL supplement to the statutory parental leave indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.maternity.base.rules import maternity_offset
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.window.rules import months_after

if TYPE_CHECKING:
    from italian_payroll_engine.absence.insured.models import MaternityRules
    from italian_payroll_engine.absence.insured.parental.hourly.inputs import (
        HourlyParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.parental.inputs import (
        ParentalLeaveEvent,
    )
    from italian_payroll_engine.absence.insured.rules import MonthPay
    from italian_payroll_engine.sickness.base.inputs import InpsSicknessBase

__all__ = [
    "CompanyParentalMonths",
    "ParentalRateStep",
    "ParentalTopUp",
    "company_integration",
    "sixth_month_days",
    "sixth_month_integration",
    "top_up_integration",
]

_MONTH_DAYS = 30
_MONTHS = 12


class ParentalRateStep(BaseModel):
    """The terms of a top-up on the days from ``valid_from``.

    ``max_days`` and ``only_standard_rate`` replace those of the rule when
    stated; the days topped up before count toward the new cap.
    ``provenance`` is stated when another text than the rule's sets the step.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    rate: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int | None = Field(None, ge=1)
    only_standard_rate: bool | None = None
    provenance: RuleProvenance | None = None


class CompanyParentalMonths(BaseModel):
    """Months of leave the employer alone pays, after those of the top-up.

    Poste art. 43 IX B.2: "un'indennità pari al 30% della retribuzione per
    ulteriori due mesi di congedo [...] qualora i periodi in questione non
    rientrino tra i mesi indennizzati per legge".

    Attributes:
        rate: Share of a thirtieth of the monthly pay due for each day.
        max_days: Days of the child paid, past ``ParentalTopUp.max_days``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int = Field(ge=1)

    def due(self, pay: MonthPay) -> Decimal:
        """Return the pay of one day.

        Returns:
            The unrounded share of a thirtieth of the monthly pay.
        """
        return self.rate * pay.monthly / _MONTH_DAYS


class ParentalTopUp(BaseModel):
    """Employer supplement, capped by previous days when the agreement says so.

    ``only_standard_rate`` excludes enhanced statutory months. Three months
    are represented as 90 days under the INPS thirty-day convention.
    ``of_monthly_pay`` measures the rate on a thirtieth of the monthly pay
    (Autoscuole art. 24 c. 6: "il 40% della retribuzione mensile"), not on
    the daily base of INPS, which holds the ratei of the extra months.
    ``later_rates`` replace ``rate`` on the days from their dates, in date
    order, under the same ``max_days`` (Unionchimica art. 46: 50% from 1
    January 2024, 60% "Dal 1°marzo 2026") unless the step sets its own
    (Materiali da costruzione PMI art. 52: 100% for six months from 1
    January 2027).  A leave of ``only_standard_rate`` is one of art. 32 c. 1
    a) and b): a single parent, of letter c), takes no step either, unless
    ``single_parent`` says so (Poste art. 43 IX B: "a ciascun dipendente").
    ``child_age_years`` ends the clause at that birthday of the child, or as
    many years from the entry into the family.  ``company_months`` follow the
    days of the cap, on the days the law leaves unpaid; such a day within
    the cap has the top-up itself.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int | None = Field(default=None, ge=1)
    covers_unindemnified: bool = False
    valid_from: date | None = None
    only_standard_rate: bool = False
    of_monthly_pay: bool = False
    later_rates: tuple[ParentalRateStep, ...] = ()
    single_parent: bool = False
    child_age_years: int | None = Field(default=None, ge=1)
    company_months: CompanyParentalMonths | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _later_in_order(self) -> Self:
        starts = [step.valid_from for step in self.later_rates]
        if starts != sorted(set(starts)) or (
            starts and self.valid_from is not None and starts[0] <= self.valid_from
        ):
            msg = f"later parental rates must follow valid_from in order; got {starts}"
            raise ValueError(msg)
        if self.company_months is not None and self.max_days is None:
            msg = "the company months follow the max_days of the top-up"
            raise ValueError(msg)
        return self

    def _step_on(self, day: date) -> ParentalRateStep | None:
        steps = (s for s in reversed(self.later_rates) if s.valid_from <= day)
        return next(steps, None)

    def rate_on(self, day: date) -> Decimal:
        """Return the rate of the top-up on ``day``.

        Returns:
            The rate of the last step in force, ``rate`` before the first.
        """
        step = self._step_on(day)
        return self.rate if step is None else step.rate

    @property
    def requires_history(self) -> bool:
        """Whether a contractual cap requires already supplemented days."""
        return self.max_days is not None or any(
            s.max_days is not None for s in self.later_rates
        )

    def max_days_on(self, day: date) -> int | None:
        """Return the days of the child the top-up covers, as of ``day``.

        Returns:
            The cap of the last step in force, ``max_days`` without its own.
        """
        step = self._step_on(day)
        if step is None or step.max_days is None:
            return self.max_days
        return step.max_days

    def covers(self, day: date, rate: Decimal | None, standard: Decimal) -> bool:
        """Return whether the clause tops up a day INPS pays at ``rate``.

        Returns:
            True from ``valid_from`` on an indemnified day, at the standard
            rate only where the terms of the day say so, and with company
            months on a day known to be paid nothing.
        """
        if rate is None and not self.covers_unindemnified:
            return False
        if self.valid_from is not None and day < self.valid_from:
            return False
        if rate == 0 and self.company_months is not None:
            return True
        step = self._step_on(day)
        only = self.only_standard_rate
        if step is not None and step.only_standard_rate is not None:
            only = step.only_standard_rate
        return not only or rate == standard

    def takes(self, event: ParentalLeaveEvent | HourlyParentalLeaveEvent) -> bool:
        """Return whether the clause is of the parent of ``event``.

        Returns:
            False for a single parent out of the months of letters a) and b).
        """
        return not (
            event.single_parent and self.only_standard_rate and not self.single_parent
        )

    def young_enough(self, day: date, counted_from: date) -> bool:
        """Return whether ``day`` is within the child's age of the clause.

        Args:
            day: The day of leave.
            counted_from: The birth, or the entry into the family.

        Returns:
            True before the birthday of ``child_age_years``, or without one.
        """
        years = self.child_age_years
        return years is None or day < months_after(counted_from, _MONTHS * years)

    def due(
        self, day: date, insurer_rate: Decimal, daily: Decimal, pay: MonthPay
    ) -> Decimal:
        """Return the supplement of one day above the share INPS pays.

        Args:
            day: The day of leave.
            insurer_rate: Rate INPS pays the day at.
            daily: Daily base INPS pays on.
            pay: Pay of the month.

        Returns:
            The unrounded supplement, zero when INPS pays as much or more.
        """
        base = pay.monthly / _MONTH_DAYS if self.of_monthly_pay else daily
        return max(self.rate_on(day) * base - insurer_rate * daily, Decimal(0))


def company_integration(
    covered: list[tuple[date, Decimal | None]],
    before: int,
    first: date,
    rules: ParentalTopUp | None,
    pay: MonthPay,
) -> tuple[int, Decimal]:
    """Return the pay of the company months, past the days of the top-up.

    A day INPS pays past the cap of the top-up counts for neither.

    Args:
        covered: The days the clause covers and the rate INPS pays on each.
        before: The days the clause paid before the first of them.
        first: First day of the run.
        rules: The clause, ``None`` without one.
        pay: The pay of the month.

    Returns:
        The days of the run between the two caps, and their pay in cents.
    """
    if rules is None or rules.company_months is None or rules.max_days is None:
        return 0, Decimal(0)
    used, days, months = before, 0, rules.company_months
    for day, rate in covered:
        if used < rules.max_days:
            used += 1
        elif rate == 0 and used < rules.max_days + months.max_days:
            used += 1
            days += day >= first
    return days, money(days * months.due(pay))


def sixth_month_days(
    event: ParentalLeaveEvent, days: list[date], rules: MaternityRules | None
) -> tuple[list[date], bool]:
    """Select parental days in the sixth month, after compulsory maternity.

    Returns:
        The covered days and whether a potentially covered leave lacks the
        end date needed to identify them.
    """
    if rules is None:
        return [], False
    if event.protection_ended_on is None:
        return [], event.started_on <= event.child_born_on + timedelta(days=180)
    first = event.protection_ended_on + timedelta(days=1)
    last = rules.next_integration_end(event.protection_ended_on)
    return [day for day in days if first <= day <= last], False


def sixth_month_integration(
    days: list[date],
    rates: dict[date, Decimal | None],
    daily: Decimal,
    rules: MaternityRules | None,
    pay: MonthPay,
    base_pay: InpsSicknessBase | None,
    rmgg: Decimal | None,
) -> Decimal:
    """Return the nonnegative sixth-month top-up net of the INPS share.

    The target is the CCNL share of a thirtieth of the monthly pay (Logistica
    art. 64 c. 1 b: "il 50% di essa per il 6° mese"); the INPS share is set
    against it as in the compulsory leave.

    Args:
        days: The eligible days.
        rates: The INPS rate of each day of the leave.
        daily: The daily base INPS pays on.
        rules: The CCNL clause, ``None`` without one.
        pay: The pay of the month.
        base_pay: The stated pay of the month before.
        rmgg: The daily base of that pay, ``None`` when not known.

    Returns:
        Employer integration on eligible parental days, rounded to cents.
    """
    if rules is None:
        return Decimal(0)
    target = (rules.next_integration_rate or Decimal(0)) * pay.monthly / _MONTH_DAYS
    total = Decimal(0)
    for day in days:
        insurer = (rates[day] or Decimal(0)) * daily
        offset = maternity_offset(insurer, rules, pay, base_pay, rmgg)
        total += max(target - offset, Decimal(0))
    return money(total)


def top_up_integration(
    days: list[date],
    rates: dict[date, Decimal | None],
    daily: Decimal,
    rules: ParentalTopUp | None,
    pay: MonthPay,
) -> Decimal:
    """Return the supplement of the eligible days net of the INPS share.

    Returns:
        The employer supplement, rounded to cents; zero without a clause.
    """
    if rules is None:
        return Decimal(0)
    due = (rules.due(day, rates[day] or Decimal(0), daily, pay) for day in days)
    return money(sum(due, Decimal(0)))
