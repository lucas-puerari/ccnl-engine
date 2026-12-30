"""Signed ABI arts. 29 (p. 56), 50 c. 6 (pp. 125-126), 91 c. 6 (p. 224).

These amounts come from an existing company agreement or personal entitlement,
not from the national table. The caller supplies the monthly individual amount.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("bancari-abi")


def _pay(*elements: IndividualElement, level: str = "3A1") -> Decimal:
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code=level,
        contract_type=Permanent(),
        roles=frozenset(),
        seniority=SeniorityFact.since(
            date(1998, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
        individual_elements=elements,
        tfr_treasury_fund=False,
    )
    return regular_period(employment=employment, month=6).period_gross


@pytest.mark.parametrize(
    ("code", "monthly"),
    [
        ("ex_premio_rendimento", "75"),
        ("precrisis_company_share", "40"),
        ("company_key_role", "120"),
    ],
)
def test_the_agreed_monthly_element_is_paid(code: str, monthly: str) -> None:
    """For example, 75.00 preserved at 3A1 increases gross by 75.00."""
    element = IndividualElement(code=code, monthly=Decimal(monthly))
    assert _pay(element) - _pay() == Decimal(monthly)


@pytest.mark.parametrize(
    ("clause", "code", "monthly", "absorbable"),
    [
        ("art. 4 insourced protected pay", "insourced_excess", "90", False),
        ("art. 100 legacy 2A3", "integration_2019", "75", False),
        ("art. 91 legacy 1999", "restructuring_1999", "60", False),
        ("art. 91 withdrawn key role", "retained_key_role", "120", True),
        ("appendix 1 conversion", "converted_excess", "50", True),
        ("appendix 1 transition", "transition_excess", "65", True),
    ],
)
def test_a_stated_protected_personal_amount_enters_the_month(
    clause: str, code: str, monthly: str, absorbable: bool
) -> None:
    """For example a EUR 90 protected excess adds EUR 90 to the month.

    The employer states pre-existing amounts and eligibility. The as-of date
    states when each absorbable amount was determined, not when it vested.
    Seniority-step and promotion absorption remain outside this scenario.
    """
    assert clause
    element = IndividualElement(
        code=code,
        monthly=Decimal(monthly),
        absorbable=absorbable,
        as_of=date(2026, 3, 1) if absorbable else None,
    )
    assert _pay(element) - _pay() == Decimal(monthly)


def test_a_company_precrisis_reduction_uses_the_agreed_smaller_share() -> None:
    """Art. 29: a company share reduced from 75 to 40 loses 35 monthly."""
    before = IndividualElement("precrisis_company_share", Decimal(75))
    after = IndividualElement("precrisis_company_share", Decimal(40))
    assert _pay(before) - _pay(after) == Decimal(35)


def test_a_quadro_receives_the_agreed_key_role_pay() -> None:
    """Art. 95(2), PDF p. 229: a company role can raise pay above the table."""
    element = IndividualElement(code="company_key_role", monthly=Decimal(120))
    assert _pay(element, level="QD3") - _pay(level="QD3") == Decimal(120)


def test_telework_does_not_change_pay_for_the_same_grade_and_hours() -> None:
    """Art. 39(12), PDF p. 104: half-time 3A1 pay is EUR 1,371.17 at either site."""
    office = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
    )
    remote = replace(office, roles=frozenset({"teleworker"}))
    assert regular_period(employment=office, month=3).period_gross == Decimal("1371.17")
    assert regular_period(employment=remote, month=3).period_gross == Decimal("1371.17")


@pytest.mark.parametrize(
    ("level", "monthly"), [("1e2A", "1239.73"), ("3A1", "1371.17")]
)
def test_a_part_timer_is_paid_at_the_prevailing_level(level: str, monthly: str) -> None:
    """Art. 38(11), PDF p. 97: more than half of the monthly hours decides.

    With 41 of 80 hours in 3A1 duties the firm assigns 3A1, with 40 it does not:
    half of 2,742.34 is 1,371.17, half of 2,479.45 is 1,239.73.
    """
    employment = Employment(
        ccnl_id="bancari-abi",
        level_code=level,
        contract_type=Permanent(),
        weekly_hours=WeeklyHours(Decimal("18.5")),
        full_time_weekly_hours=WeeklyHours(Decimal(37)),
        seniority=SeniorityFact.since(
            date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        pension_fund=NoPensionFund(),
    )
    paid = regular_period(employment=employment, month=3).period_gross
    assert paid == Decimal(monthly)
