"""CCNL supplement to the statutory parental leave indemnity."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Annotated

from pydantic import BaseModel, ConfigDict, Field

from ccnl_engine.absence.insured.maternity_base import maternity_offset
from ccnl_engine.pay_item.rounding.policies import money
from ccnl_engine.provenance.source.rule.models import RuleProvenance

if TYPE_CHECKING:
    from ccnl_engine.absence.insured.models import MaternityRules
    from ccnl_engine.absence.insured.parental.inputs import ParentalLeaveEvent
    from ccnl_engine.absence.insured.rules import MonthPay
    from ccnl_engine.sickness.base.inputs import InpsSicknessBase

__all__ = [
    "ParentalTopUp",
    "sixth_month_days",
    "sixth_month_integration",
    "top_up_integration",
]

_MONTH_DAYS = 30


class ParentalTopUp(BaseModel):
    """Employer supplement capped by days previously supplemented.

    ``only_standard_rate`` excludes enhanced statutory months. Three months
    are represented as 90 days under the INPS thirty-day convention.
    ``of_monthly_pay`` measures the rate on a thirtieth of the monthly pay
    (Autoscuole art. 24 c. 6: "il 40% della retribuzione mensile"), not on
    the daily base of INPS, which holds the ratei of the extra months.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rate: Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]
    max_days: int = Field(ge=1)
    valid_from: date | None = None
    only_standard_rate: bool = False
    of_monthly_pay: bool = False
    provenance: RuleProvenance

    def due(self, insurer_rate: Decimal, daily: Decimal, pay: MonthPay) -> Decimal:
        """Return the supplement of one day above the share INPS pays.

        Args:
            insurer_rate: Rate INPS pays the day at.
            daily: Daily base INPS pays on.
            pay: Pay of the month.

        Returns:
            The unrounded supplement, zero when INPS pays as much or more.
        """
        base = pay.monthly / _MONTH_DAYS if self.of_monthly_pay else daily
        return max(self.rate * base - insurer_rate * daily, Decimal(0))


def sixth_month_days(
    event: ParentalLeaveEvent, days: list[date], rules: MaternityRules | None
) -> tuple[list[date], bool]:
    """Select parental days in the 30 days after compulsory maternity.

    Returns:
        The covered days and whether a potentially covered leave lacks the
        end date needed to identify them.
    """
    if rules is None:
        return [], False
    if event.protection_ended_on is None:
        return [], event.started_on <= event.child_born_on + timedelta(days=180)
    first = event.protection_ended_on + timedelta(days=1)
    last = event.protection_ended_on + timedelta(days=rules.next_integration_days or 0)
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
    due = (rules.due(rates[day] or Decimal(0), daily, pay) for day in days)
    return money(sum(due, Decimal(0)))
