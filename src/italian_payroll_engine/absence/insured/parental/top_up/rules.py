"""CCNL supplement to the statutory parental leave indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.maternity.base.rules import maternity_offset
from italian_payroll_engine.absence.insured.parental.rules import (
    add_years,
    reference_day,
)
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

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
    "rule_for_child",
    "sixth_month_days",
    "sixth_month_integration",
    "stated_rule",
    "top_up_integration",
]

_MONTH_DAYS = 30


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
    ``added_to_insurer`` pays ``rate`` on top of the INPS indemnity, up to the
    whole base together, instead of up to ``rate`` (Legno art. 43: "pari al 30%
    della retribuzione", the sum "non potrà superare il 100%").
    ``child_age_years`` ends the clause on that birthday ("fino al sesto anno di
    vita"), which :func:`rule_for_child` writes in ``valid_until``, the first
    day out.  ``company_months`` follow the days of the cap, on the days the
    law leaves unpaid; such a day within the cap has the top-up itself.
    ``earlier_clause_open`` says that the days before ``valid_from`` have
    another clause, not modelled: their leave is reported so.
    ``only_unindemnified`` is a month after those INPS pays: a day with an
    indemnity has no top-up and does not use ``max_days`` (Distribuzione
    cooperativa: "un ulteriore mese di astensione facoltativa").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int | None = Field(default=None, ge=1)
    covers_unindemnified: bool = False
    only_unindemnified: bool = False
    valid_from: date | None = None
    only_standard_rate: bool = False
    of_monthly_pay: bool = False
    added_to_insurer: bool = False
    child_age_years: int | None = Field(default=None, ge=1)
    valid_until: date | None = None
    earlier_clause_open: bool = False
    later_rates: tuple[ParentalRateStep, ...] = ()
    single_parent: bool = False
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
            True from ``valid_from`` to ``valid_until`` on an indemnified day,
            at the standard rate only where the terms of the day say so, and
            with company months on a day known to be paid nothing.
        """
        if rate is None and not (self.covers_unindemnified or self.only_unindemnified):
            return False
        if rate is not None and self.only_unindemnified:
            return False
        if self.valid_from is not None and day < self.valid_from:
            return False
        if self.valid_until is not None and day >= self.valid_until:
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
        target, insurer = self.rate_on(day) * base, insurer_rate * daily
        if self.added_to_insurer:
            target = min(target + insurer, base)
        return max(target - insurer, Decimal(0))


def rule_for_child(
    rule: ParentalTopUp | None,
    event: ParentalLeaveEvent | HourlyParentalLeaveEvent,
) -> ParentalTopUp | None:
    """Return the top-up with the last day the age of the child allows.

    Returns:
        ``rule``, ended on the birthday of ``child_age_years`` when it has one;
        for an adopted or fostered child the years run from the entry into the
        family, as those of the leave (art. 36 D.Lgs. 151/2001).
    """
    if rule is None or rule.child_age_years is None:
        return rule
    end = add_years(reference_day(event), rule.child_age_years)
    return rule.model_copy(update={"valid_until": end})


def stated_rule(rule: ParentalTopUp | None, first: date) -> ParentalTopUp | None:
    """Return the rule when it says what the CCNL adds from ``first``.

    Returns:
        ``None`` without a rule, and for days before ``valid_from`` that have
        another clause the rule does not hold.
    """
    if rule is None or rule.valid_from is None or not rule.earlier_clause_open:
        return rule
    return None if first < rule.valid_from else rule


def company_integration(
    covered: list[tuple[date, Decimal | None]],
    before: int | None,
    first: date,
    rules: ParentalTopUp | None,
    pay: MonthPay,
) -> tuple[int, Decimal]:
    """Return the pay of the company months, past the days of the top-up.

    A day INPS pays past the cap of the top-up counts for neither.

    Args:
        covered: The days the clause covers and the rate INPS pays on each.
        before: The days the clause paid before the first of them; without it
            no day is covered.
        first: First day of the run.
        rules: The clause, ``None`` without one.
        pay: The pay of the month.

    Returns:
        The days of the run between the two caps, and their pay in cents.
    """
    if rules is None or rules.company_months is None or rules.max_days is None:
        return 0, Decimal(0)
    used, days, months = before or 0, 0, rules.company_months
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
