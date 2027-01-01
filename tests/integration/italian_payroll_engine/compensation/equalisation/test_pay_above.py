"""The pay above the CCNL of the year before, stated by the request.

Federmeccanica art. 13 and Confapi art. 48: the 485 EUR of the elemento
perequativo are reduced "fino a concorrenza" by the pay above the CCNL the
worker received in the year before.  Stated, the run deducts it; not
stated, it reads the individual elements and names the missing fact.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employer.headcount.models import Headcount
from italian_payroll_engine.employer.inputs import EmployerProfile
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, PriorYearTaxFacts
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult


def _june(prior: PriorYearTaxFacts, premium: bool | None) -> PeriodResult:
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        seniority=new_hire(2020),
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        contract_type=Permanent(),
    )
    employer = EmployerProfile(
        provincial_pay_element=False,
        headcount=Headcount(50),
        second_level_premium=premium,
    )
    return regular_period(
        employment=employment,
        month=6,
        employer=employer,
        current_year=employment_only(),
        prior_year=prior,
    )


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


def test_an_unstated_pay_is_a_missing_fact() -> None:
    """Federmeccanica in June: owed, no company bargaining, pay not stated."""
    unknown = _june(PriorYearTaxFacts(), premium=False)
    stated = _june(PriorYearTaxFacts(pay_above_ccnl=Decimal(100)), premium=False)
    company = _june(PriorYearTaxFacts(), premium=True)
    open_ = _june(PriorYearTaxFacts(), premium=None)
    assert "pay_above_ccnl_unknown" in _codes(unknown)
    (issue,) = (i for i in unknown.issues if i.code == "pay_above_ccnl_unknown")
    assert issue.fact == "pay_above_ccnl"
    assert "pay_above_ccnl_unknown" not in _codes(stated)
    assert "pay_above_ccnl_unknown" not in _codes(company)
    assert "pay_above_ccnl_unknown" not in _codes(open_)


def test_a_month_without_the_element_needs_no_pay() -> None:
    """March pays no elemento perequativo."""
    employment = Employment(
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        seniority=new_hire(2020),
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        contract_type=Permanent(),
    )
    employer = EmployerProfile(
        provincial_pay_element=False,
        headcount=Headcount(50),
        second_level_premium=False,
    )
    result = regular_period(
        employment=employment,
        month=3,
        employer=employer,
        current_year=employment_only(),
    )
    assert "pay_above_ccnl_unknown" not in _codes(result)


@pytest.mark.parametrize(
    ("month", "premium", "raised"),
    [(6, False, True), (6, True, False), (3, False, False)],
)
def test_an_unstated_service_is_a_missing_fact(
    month: int, premium: bool, raised: bool
) -> None:
    """Without the dates of the job June pays no element, and says it."""
    result = regular_period(
        employment=Employment(
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            seniority=new_hire(2020),
            contract_type=Permanent(),
        ),
        month=month,
        employer=EmployerProfile(
            provincial_pay_element=False,
            headcount=Headcount(50),
            second_level_premium=premium,
        ),
        current_year=employment_only(),
    )
    found = [i for i in result.issues if i.code == "equalisation_service_unknown"]
    assert [(i.cause, i.capability, i.status, i.message) for i in found] == [
        (
            IssueCause.CONDITION,
            "base_salary",
            CalculationStatus.INCOMPLETE,
            (
                "the element (elemento_perequativo) falls due in this run for the "
                "months of service of its year, which the request does not state: "
                "nothing is paid for it; state Employment.employment_period"
            ),
        )
    ][: int(raised)]
    assert "pay_above_ccnl_unknown" not in _codes(result)
