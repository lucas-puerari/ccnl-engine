"""Research pay: signed 1996, 2002, 2006, 2018 and 2024 clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run(
    level: str = "IV",
    *,
    employment_period: EmploymentPeriod | None = None,
    seniority: SeniorityFact | None = None,
    individual_elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    period = employment_period or EmploymentPeriod(date(2020, 1, 1))
    return commercio_run(
        ccnl_id="enti-ricerca-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        employment_period=period,
        seniority=seniority
        or SeniorityFact.since(period.started_on, SenioritySource.EMPLOYER_RECORDS),
        individual_elements=individual_elements,
    )


def _elements(*elements: IndividualElement, level: str = "IV") -> dict[str, Decimal]:
    result = _run(level, individual_elements=elements)
    return {
        element.code: sum(
            (
                item.amount
                for item in result.pay_items
                if getattr(item, "allowance_code", None) == element.code
            ),
            Decimal(0),
        )
        for element in elements
    }


def test_research_leave_below_host_threshold_keeps_fixed_pay() -> None:
    """2024 art. 139(1) p. 163: EUR 70 host < 75% of EUR 100 mission.

    The employer establishes eligibility and records no unpaid absence;
    C3 p. 24 sets IV at EUR 31,148.85 / 12 = EUR 2,595.74.
    """
    assert amounts(_run(), "base_salary") == [Decimal("2595.74")]


def test_special_researcher_duty_paid_as_locally_awarded_element() -> None:
    """2002 art. 9, collection p. 109: decentralized criteria and funds.

    The employer's EUR 130 monthly award is due for 13 months.
    """
    assert _elements(IndividualElement("researcher_special", Decimal(130))) == {
        "researcher_special": Decimal(130)
    }


def test_researcher_approved_historical_awards() -> None:
    """The employer's distinct approved direction and registration amounts pay."""
    assert _elements(
        IndividualElement("research_direction", Decimal(400)),
        IndividualElement("professional_registration", Decimal(125)),
        level="III",
    ) == {"research_direction": Decimal(400), "professional_registration": Decimal(125)}


def test_historical_researcher_ivp_survives_in_2026() -> None:
    """2002 art. 8 table N, collection p. 111: III EUR 85.22 monthly x13.

    2009 table G adds 17.54; 2018 adds 9.30; 2021 adds 5.60;
    2024 adds 6.60: 85.22 + 17.54 + 9.30 + 5.60 + 6.60 = 124.26.
    """
    result = _run("III")
    assert [
        item.amount
        for item in result.pay_items
        if getattr(item, "allowance_code", None) == "IND_VALORIZZAZIONE"
    ] == [Decimal("124.26")]


def test_responsibility_award_is_employer_stated_for_twelve_months() -> None:
    """2006 art. 10, collection p. 103: local EUR 1,440 / 12 = EUR 120."""
    assert _elements(
        IndividualElement("local_responsibility", Decimal(120), extra_months=False)
    ) == {"local_responsibility": Decimal(120)}


def test_prior_same_body_fixed_term_service_counts() -> None:
    """2024 art. 142(7) p. 169; 2026 C4 p. 25, III first two bands.

    Permanent appointment 2025-01-01 follows fixed-term service from
    2022-01-01 in the same area and body. On 2026-03-01, four years
    recognized service reaches band 2: EUR 37,453.78 / 12 = 3,121.15.
    Without that service, band 1: EUR 34,705.29 / 12 = 2,892.11.
    """
    period = EmploymentPeriod(date(2025, 1, 1))
    credited = _run(
        "III",
        employment_period=period,
        seniority=SeniorityFact.since(
            date(2022, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
    )
    uncredited = _run("III", employment_period=period)
    assert sum(
        amounts(credited, "base_salary") + amounts(credited, "seniority")
    ) == Decimal("3121.15")
    assert sum(
        amounts(uncredited, "base_salary") + amounts(uncredited, "seniority")
    ) == Decimal("2892.11")


def test_awarded_iv_progression_differential() -> None:
    """2002 art. 53, collection pp. 41-42: local selection awards positions.

    Employer records an awarded EUR 75 monthly personal differential;
    this is additional to the 2026 IV tabellare of EUR 2,595.74.
    """
    result = _run(individual_elements=(IndividualElement("iv_position", Decimal(75)),))
    assert amounts(result, "base_salary") == [Decimal("2595.74")]
    assert [
        item.amount
        for item in result.pay_items
        if getattr(item, "allowance_code", None) == "iv_position"
    ] == [Decimal(75)]


def test_awarded_super_iv_differential() -> None:
    """April 2018 Art. 89(2), physical pp. 118-119, adds Super IV.

    For a level IV administrative officer, May 2009 Table C (physical
    p. 13) provides EUR 1,198.18 / 13 = EUR 92.17 per instalment.
    """
    result = _run(
        individual_elements=(IndividualElement("super_iv", Decimal("92.17")),)
    )
    assert amounts(result, "base_salary") == [Decimal("2595.74")]
    assert result.period_gross - _run().period_gross == Decimal("92.17")


def test_preserved_ria_is_personal_fixed_pay() -> None:
    """1996 art. 38(1)(A)(2), collection p. 89: pre-1996 accrued RIA.

    The employer's preserved EUR 42.50 is paid on top of the IV salary.
    """
    assert _elements(
        IndividualElement("preserved_ria", Decimal("42.50"), absorbable=False)
    ) == {"preserved_ria": Decimal("42.50")}
