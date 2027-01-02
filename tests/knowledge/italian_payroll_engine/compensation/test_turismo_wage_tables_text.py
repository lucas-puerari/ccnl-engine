"""Federalberghi, renewal a84052fc9e30, arts. 152 and 155.

Art. 152, p. 42: "Ai rispettivi livelli ... corrisponde un valore di paga
base nazionale conglobata mensile" (scan, OCR corrected). May 2026 table:
A 2416.82; B 2237.53; 1 2084.71; 2 1905.40; 3 1797.04;
4 1695.69; 5 1590.27; 6s 1529.13; 6 1507.45; 7 1412.60 EUR.
Art. 155(3), 2018 text 47f71f5f3f9e p. 138: "il compenso orario
omnicomprensivo lordo rapportato ad un servizio minimo di quattro ore"
(scan, OCR corrected). Renewal table p. 44 gives 4 15.58; 5 14.85;
6s 14.20; 6 14.03; 7 13.13 EUR per hour (scan, OCR corrected).

Art. 155 c. 1: the territorial agreements add their elements to the national
rate.  Level 4 in May 2026, six hours of one service and 1.00 of territorial
element: 6 x (15.58 + 1.00) = 99.48.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import ContributableHours, FixedTerm, NoPensionFund
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_C = load_ccnl("turismo-federalberghi")


@pytest.mark.census("turismo-federalberghi")
def test_may_2026_base_salary_follows_ten_level_table() -> None:
    """May 2026 monthly minima range from 2416.82 EUR (A) to 1412.60 (7)."""
    assert {
        level.code: level.base_salary.value_at(date(2026, 5, 1)) for level in _C.levels
    } == {
        "A": Decimal("2416.82"),
        "B": Decimal("2237.53"),
        "1": Decimal("2084.71"),
        "2": Decimal("1905.40"),
        "3": Decimal("1797.04"),
        "4": Decimal("1695.69"),
        "5": Decimal("1590.27"),
        "6s": Decimal("1529.13"),
        "6": Decimal("1507.45"),
        "7": Decimal("1412.60"),
    }


@pytest.mark.census("turismo-federalberghi")
def test_extra_service_has_four_hour_minimum() -> None:
    """Extra hourly service is paid for at least four hours."""
    hourly = _C.parameters.hourly_pay
    if hourly is None:
        pytest.fail("missing hourly pay")
    assert hourly.minimum_service_hours == 4


@pytest.mark.census("turismo-federalberghi")
def test_extra_hourly_rates_follow_2026_table() -> None:
    """Extra hourly rates for levels 4-7 run from 15.58 to 13.13 EUR."""
    hourly = _C.parameters.hourly_pay
    if hourly is None:
        pytest.fail("missing hourly pay")
    assert {r.level: r.rate.value_at(date(2026, 5, 1)) for r in hourly.rates} == {
        "4": Decimal("15.58"),
        "5": Decimal("14.85"),
        "6s": Decimal("14.20"),
        "6": Decimal("14.03"),
        "7": Decimal("13.13"),
    }


@pytest.mark.census("turismo-federalberghi")
def test_a_territorial_element_adds_to_the_extra_rate() -> None:
    """99.48 for the six hours of level 4."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 5),
            payment_date=date(2026, 5, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                contract_type=FixedTerm(),
                seniority=new_hire(2026),
                pension_fund=NoPensionFund(),
                roles=frozenset({"extra"}),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                ordinary_hours_worked=ContributableHours(
                    Decimal(6), services=(Decimal(6),)
                ),
                hourly_pay_elements=Decimal("1.00"),
            ),
        )
    )

    base = [i.amount for i in result.pay_items if i.kind == "base_salary_earning"]
    assert base == [Decimal("99.48")]
