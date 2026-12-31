"""The daily injury treatment of the edilizia operai, by hourly coefficients.

The edilizia CCNLs pay an operaio, for each day INAIL indemnifies, Sundays
included, "un trattamento economico giornaliero pari all'importo che
risulta moltiplicando le quote orarie sottoindicate della retribuzione
costituita dal minimo di paga base, dalla indennità territoriale di settore
e dalla indennità di contingenza, per il numero di ore corrispondente alla
divisione per sette dell'orario contrattuale settimanale": the hourly base
times a coefficient by day of the absence (0.2538 to day 90, 0.0574 from
day 91) times the weekly hours over seven.  The treatment is paid beside
the statutory waiting period and the INAIL indemnity, whatever they are.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import timedelta
from decimal import Decimal
from typing import TYPE_CHECKING, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.compensation.hourly.base.rules import hourly_elements
from italian_payroll_engine.pay_item.rounding.policies import money

if TYPE_CHECKING:
    from datetime import date

    from italian_payroll_engine.absence.insured.injury.inputs import WorkInjuryEvent
    from italian_payroll_engine.absence.insured.models import InjuryRules
    from italian_payroll_engine.absence.insured.rules import InsuredPay
    from italian_payroll_engine.absence.insured.services import InsuredTerms
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain

__all__ = ["HourlyInjuryBand", "HourlyInjuryIntegration", "with_hourly_injury"]

_ZERO = Decimal(0)


class HourlyInjuryBand(BaseModel):
    """Coefficient of the days of an injury from ``day_from``.

    Attributes:
        day_from: First day of the band, counted from the injury (the
            injury day is 0).
        day_until: First day past the band; ``None`` for no end.
        coefficient: Multiplier of the hourly base.

    Raises:
        ValueError: When the band is empty.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    day_until: int | None = None
    coefficient: Decimal = Field(gt=0, le=1)

    @model_validator(mode="after")
    def _check(self) -> Self:
        if self.day_until is not None and self.day_until <= self.day_from:
            msg = "an injury band ends after it starts"
            raise ValueError(msg)
        return self

    def holds(self, index: int) -> bool:
        """Return whether day ``index`` of the injury is within the band.

        Returns:
            ``True`` from ``day_from`` up to the day before ``day_until``.
        """
        return self.day_from <= index and (
            self.day_until is None or index < self.day_until
        )


class HourlyInjuryIntegration(BaseModel):
    """The daily treatment of an operaio paid by the hour after an injury.

    Attributes:
        base_allowances: Codes of the allowances of the pay chain in the
            hourly base, beside the minimo.
        standard_weekly_hours: Contractual weekly hours, for a worker who
            states none.
        week_days: Days the weekly hours are divided by, 7.
        bands: Coefficients by day of the injury.
        absence_reduction: Whether the treatment is cut by one part in the
            hourly divisor of the worker for each hour of unjustified absence
            in the calendar month before (Edilizia ANCE Art. 27: "ridotto di
            1/173 per ogni ora di assenza ingiustificata", 1/208 for the
            operai discontinui).
        disease_days: Days the job of an occupational disease is kept, and the
            treatment paid (Edilizia Artigianato art. 28: nine months);
            ``None`` for no limit apart from that of an injury.

    Raises:
        ValueError: Without a band, or with bands out of day order.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    base_allowances: tuple[str, ...] = ()
    standard_weekly_hours: Decimal = Field(gt=0)
    week_days: int = Field(ge=1, le=7)
    bands: tuple[HourlyInjuryBand, ...]
    absence_reduction: bool = False
    disease_days: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _check(self) -> Self:
        days = [b.day_from for b in self.bands]
        if not days or days != sorted(set(days)):
            msg = f"injury coefficient bands must be in day order; got {days}"
            raise ValueError(msg)
        return self

    def coefficient(self, index: int) -> Decimal:
        """Return the coefficient of day ``index`` of the injury.

        Returns:
            The coefficient of the first band holding the day, else zero.
        """
        return next((b.coefficient for b in self.bands if b.holds(index)), _ZERO)

    def pay(
        self,
        chain: MonthlyPayChain,
        divisor: Decimal,
        weekly_hours: Decimal | None,
        injury_on: date,
        first: date,
        last: date,
        absence_hours: Decimal | None = None,
    ) -> Decimal:
        """Return the treatment of the days ``first`` to ``last``.

        Args:
            chain: Full-time pay chain of a month.
            divisor: Hourly divisor of the CCNL.
            weekly_hours: The worker's contracted weekly hours, ``None``
                for the contractual ones.
            injury_on: Day of the injury.
            first: First day of the inability in the month.
            last: Last day of the inability in the month.
            absence_hours: Hours of unjustified absence of the month before.

        Returns:
            The sum of each calendar day's coefficient times the hourly
            base (the named monthly elements over ``divisor``, the named
            elements paid by the hour at their rate on ``first``) times the
            daily hours, less the cut for ``absence_hours``, rounded once.
        """
        named = self.base_allowances
        base = chain.base + sum(
            (v for a, v in chain.allowances if a.code in named), _ZERO
        )
        hourly = base / divisor + hourly_elements(
            chain, first, lambda allowance: allowance.code in named
        )
        daily = (weekly_hours or self.standard_weekly_hours) / self.week_days
        coefficients = sum(
            (
                self.coefficient((first - injury_on).days + n)
                for n in range((last - first).days + 1)
            ),
            _ZERO,
        )
        kept = Decimal(1)
        if self.absence_reduction and absence_hours:
            kept = max(_ZERO, 1 - absence_hours / divisor)
        return money(hourly * daily * coefficients * kept)


def with_hourly_injury(
    pay: InsuredPay,
    rules: InjuryRules | None,
    terms: InsuredTerms,
    event: WorkInjuryEvent,
    span: tuple[date, date],
) -> tuple[InsuredPay, InjuryRules | None]:
    """Add the hourly treatment of a worker paid by the hour to the top-up.

    Returns:
        ``pay`` with the treatment of the days of ``span`` added to its
        integration, and ``rules``.  The treatment is the clause of the
        operai paid by the hour: another worker has no CCNL treatment,
        ``pay`` and ``None``.
    """
    spec = None if rules is None else rules.hourly_integration
    if spec is None or rules is None:
        return pay, rules
    chain = terms.hourly_chain
    if not terms.paid_by_the_hour or chain is None:
        return pay, None
    amount = spec.pay(
        chain,
        terms.hourly_divisor,
        terms.contract_hours,
        event.injury_on,
        max(span[0], event.injury_on + timedelta(days=1)),
        span[1],
        event.unjustified_absence_hours_before,
    )
    return replace(pay, integration=pay.integration + amount), rules
