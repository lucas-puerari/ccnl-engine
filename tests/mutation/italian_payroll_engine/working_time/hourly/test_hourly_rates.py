"""The elements paid by the hour in the base of a premium and of the notice."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.indemnity.rules import hourly_month
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import MissingRuleError
<<<<<<< HEAD
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
=======
from italian_payroll_engine.variable_pay.travel.terms import TravelTerms
>>>>>>> origin/main
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.hourly.components.rules import (
    with_hourly_rates,
)
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

_DAY = date(2026, 3, 1)


def _series(value: str) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(value)
            ),
        )
    )


def _element(
    code: str, rate: str | None, *, territorial: bool = False, tfr_relevant: bool = True
) -> tuple[Allowance, Decimal]:
    allowance = Allowance(
        code=code,
        description=code,
        monthly=_series("0"),
        hourly=None if rate is None else _series(rate),
        territorial=territorial,
        tfr_relevant=tfr_relevant,
    )
    return allowance, Decimal(0)


def _chain(*elements: tuple[Allowance, Decimal]) -> MonthlyPayChain:
    return MonthlyPayChain(
        base=Decimal(1000), seniority=Decimal(0), allowances=elements
    )


def test_a_rate_joins_the_element_of_its_code() -> None:
    """The rate times the divisor, only for the codes the clause names."""
    chain = _chain(_element("its", "1.5"), _element("meal", "2"))
    parts = (("base_salary", Decimal(1000)), ("its", Decimal(0)), ("meal", Decimal(0)))
    assert with_hourly_rates(parts, chain, ("its",), _DAY, Decimal(100)) == (
        ("base_salary", Decimal(1000)),
        ("its", Decimal(150)),
        ("meal", Decimal(0)),
    )


def test_the_month_of_the_hourly_rates() -> None:
    """The rates of the institutes: no EVR, no element paid by the month."""
    chain = _chain(
        _element("its", "1.5", territorial=True),
        _element("evr", "0.3", territorial=True, tfr_relevant=False),
        _element("meal", "0.5"),
        _element("monthly", None, territorial=True),
    )
    assert hourly_month(chain, _DAY, Decimal(100)) == Decimal("200.00")


def test_an_element_of_the_hour_alone() -> None:
    """The premium leaves it out, the hour keeps it."""
    base = HourlyBase(
        rate=Decimal(12),
        monthly=Decimal(1200),
        divisor=Decimal(100),
        method=HourlyBaseMethod.GROSS_INCL_ALLOWANCES,
        components=(("base_salary", Decimal(1000)), ("team", Decimal(200))),
    )
    premium = base.for_premium(("team",))
    assert (premium.rate, premium.hour_rate) == (Decimal(10), Decimal(12))


def test_a_diaria_on_the_hour_needs_the_hour() -> None:
    """Without an hourly base the run cannot pay the share."""
    share = TravelDailyShare(
        rate=Decimal("0.1"),
        base="hourly",
        divisor=Decimal(1),
        day_trip_hour_rate=Decimal("0.1"),
        day_trip_hour_divisor=Decimal(1),
    )
    with pytest.raises(MissingRuleError):
        TravelTerms(rules=None, ruleset="x").share_base(share, _DAY)


def test_a_diaria_on_the_hour_has_no_divisor() -> None:
    """The hour is already over its divisor."""
    with pytest.raises(ValidationError):
        TravelDailyShare(rate=Decimal("0.1"), base="hourly")
