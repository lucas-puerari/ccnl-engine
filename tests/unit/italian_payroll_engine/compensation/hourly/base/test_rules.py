"""Hourly percentage bases, qualifying facts and separate holiday pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.hourly.base.rules import (
    holidays_by_the_hour,
    hourly_elements,
    percentage_base,
    percentage_due,
)
from italian_payroll_engine.compensation.hourly.models import HourlyPercentage
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import MissingRequiredFactError
from italian_payroll_engine.inputs import (
    ContributableHours,
    FixedTerm,
    Permanent,
    WorkerCategory,
)
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId

_DAY = date(2026, 6, 1)
_FIPE = PeriodCalculationRequest(
    employer=EmployerProfile(headcount=Headcount(20)),
    ccnl_id="pubblici-esercizi-fipe-angem",
    level_code="4",
    period_id=PeriodId(2026, 6),
    payment_date=date(2026, 6, 26),
)


@pytest.mark.parametrize(
    ("request_facts", "separate"),
    [
        pytest.param(_FIPE, False, id="monthly"),
        pytest.param(
            replace(
                _FIPE,
                roles=frozenset({"percentualista"}),
                service_percentage_pay=Decimal(2000),
            ),
            True,
            id="service-percentage",
        ),
        pytest.param(
            replace(
                _FIPE,
                roles=frozenset({"extra"}),
                ordinary_hours_worked=ContributableHours(
                    Decimal(8), services=(Decimal(8),)
                ),
            ),
            False,
            id="hourly-without-holiday-clause",
        ),
        pytest.param(
            replace(
                _FIPE,
                ccnl_id="edilizia-ance",
                level_code="2",
                category=WorkerCategory.OPERAIO,
                ordinary_hours_worked=ContributableHours(Decimal(160)),
            ),
            True,
            id="hourly-with-holiday-clause",
        ),
    ],
)
def test_only_separately_paid_holidays_displace_the_sunday_quota(
    request_facts: PeriodCalculationRequest, *, separate: bool
) -> None:
    """ANCE art. 17 pays eight hours; FIPE art. 132 pays a day to percentualisti."""
    ctx = build_context(request_facts, bundled_repository(), bundled_policies())

    assert holidays_by_the_hour(ctx) is separate


def _rate(value: str, *, start: date = _DAY) -> TimeSeries:
    return TimeSeries(
        periods=(
            ValidityPeriod(valid_from=start, valid_until=None, value=Decimal(value)),
        )
    )


@pytest.mark.parametrize(
    ("whole", "expected"),
    [
        pytest.param(False, 1020, id="named-elements"),
        pytest.param(True, 1080, id="whole-pay"),
    ],
)
def test_the_percentage_base_adds_the_eligible_paid_elements(
    *, whole: bool, expected: int
) -> None:
    """Named: 1000 + 20. Whole pay: also add 50 seniority and 10 unnamed cash."""
    percentage = HourlyPercentage.model_validate({
        "code": "SHARE",
        "description": "Pay share",
        "rate": _rate("0.10"),
        "settlement": "cash",
        "base_allowances": ("NAMED",),
        "whole_pay": whole,
        "provenance": {"status": "missing"},
    })
    named = Allowance(
        code="NAMED", description="Named cash element", monthly=_rate("20")
    )
    other = Allowance(
        code="OTHER", description="Other cash element", monthly=_rate("10")
    )
    chain = MonthlyPayChain(
        Decimal(1000), Decimal(50), ((named, Decimal(20)), (other, Decimal(10)))
    )

    assert percentage_base(chain, percentage) == Decimal(expected)


@pytest.mark.parametrize(
    ("day", "included", "expected"),
    [
        pytest.param(date(2026, 5, 31), True, "0.50", id="old-rate"),
        pytest.param(_DAY, True, "0.75", id="new-rate"),
        pytest.param(_DAY, False, "0", id="no-eligible-allowances"),
    ],
)
def test_hourly_elements_return_dated_decimal_rates_only(
    day: date, *, included: bool, expected: str
) -> None:
    """The rate rises from 0.50 to 0.75; an empty selection gives Decimal zero."""
    hourly = TimeSeries(
        periods=(
            ValidityPeriod(
                valid_from=date(2026, 1, 1),
                valid_until=_DAY,
                value=Decimal("0.50"),
            ),
            ValidityPeriod(valid_from=_DAY, valid_until=None, value=Decimal("0.75")),
        )
    )
    element = Allowance(
        code="HOURLY", description="Hourly allowance", monthly=_rate("0"), hourly=hourly
    )
    chain = MonthlyPayChain(Decimal(1000), Decimal(0), ((element, Decimal(0)),))

    found = hourly_elements(
        chain, day, lambda allowance: included and allowance.code == "HOURLY"
    )

    assert isinstance(found, Decimal)
    assert found == Decimal(expected)


def _element() -> HourlyPercentage:
    rule = load_ccnl("operai-agricoli-florovivaisti").parameters.fixed_term_pay
    assert rule is not None
    (element,) = (p for p in rule.hourly_pay.percentages if p.fixed_term_years)
    return element


@pytest.mark.parametrize(
    ("contract", "due"),
    [
        (FixedTerm(qualifying_years=3), True),
        (FixedTerm(qualifying_years=2), False),
        (Permanent(), False),
    ],
    ids=["three-years", "two-years", "permanent"],
)
def test_the_element_needs_three_years(
    contract: FixedTerm | Permanent, due: bool
) -> None:
    """Art. 54-bis: three qualifying years of 150 days, from 1 January 2027.

    Verbale 28/05/2026, p. 34: an OTD with three consecutive years of 150 days
    with the employer is paid 0.4% of the salario contrattuale on the hours.

    The rate is 0 from 2022 to 2026 and the series starts in 2022: before
    either, nothing is due.
    """
    element = _element()
    assert percentage_due(element, contract, date(2027, 3, 1), None) is due
    assert not percentage_due(element, contract, date(2026, 12, 31), None)
    assert not percentage_due(element, contract, date(2021, 1, 1), None)


def test_unknown_years_are_a_missing_fact() -> None:
    """Unknown qualifying years block base salary once the clause is in force."""
    with pytest.raises(MissingRequiredFactError, match="qualifying_years") as raised:
        percentage_due(_element(), FixedTerm(), date(2027, 3, 1), None)

    assert raised.value.feature == "base_salary"
