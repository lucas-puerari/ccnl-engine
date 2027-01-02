"""Joint AIOP-ARIS CCNL, Arts. 50-51, 66, 73 and Table 2, pp. 72-73, 96, 99, 104-105."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_CCNL = "sanita-privata-aiop-aris"
_COHORT = frozenset({"legacy_health_profession"})
pytestmark = pytest.mark.census("sanita-privata-aiop-aris")


def _tfr_base(result: PeriodResult) -> object:
    """Read the month's TFR decision.

    Returns:
        The pay base credited in the run.
    """
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    ("grade", "salary", "personal"),
    [
        ("D", "1953.87", "51.60"),
        ("D1", "2022.94", "29.18"),
        ("D2", "2084.77", "29.18"),
        ("D3", "2147.12", "3.31"),
    ],
    ids=["D", "D1", "D2", "D3"],
)
def test_table_two_is_repriced_by_destination_grade(
    grade: str, salary: str, personal: str
) -> None:
    """March: 619.23, 350.16, 350.16 and 39.77 each divided by 12.

    Compare identical grade and tenure without declaring the historical award.
    The allowance joins gross and TFR, but not the Art. 66 thirteenth.
    """
    employment = EmploymentPeriod(date(1999, 1, 1))
    run = commercio_run(
        ccnl_id=_CCNL, level_code=grade, roles=_COHORT, employment_period=employment
    )
    plain = commercio_run(ccnl_id=_CCNL, level_code=grade, employment_period=employment)
    thirteenth = commercio_run(
        ccnl_id=_CCNL,
        level_code=grade,
        roles=_COHORT,
        employment_period=employment,
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
    )
    assert plain.period_gross == thirteenth.period_gross == Decimal(salary)
    assert run.period_gross == Decimal(salary) + Decimal(personal)
    assert _tfr_base(run) == run.period_gross


@pytest.mark.parametrize(("grade", "salary"), [("D4", "2209.98"), ("DS", "2101.08")])
def test_a_holder_reaching_an_unlisted_grade_gets_a_limit_notice(
    grade: str, salary: str
) -> None:
    """Table 2 ends at D3: do not infer another amount for D4 or DS."""
    employment = EmploymentPeriod(date(1999, 1, 1))
    award = commercio_run(
        ccnl_id=_CCNL, level_code=grade, roles=_COHORT, employment_period=employment
    )
    plain = commercio_run(ccnl_id=_CCNL, level_code=grade, employment_period=employment)
    listed = commercio_run(
        ccnl_id=_CCNL, level_code="D3", roles=_COHORT, employment_period=employment
    )
    variant = "legacy_personal_award_unlisted_grade"
    assert award.period_gross == plain.period_gross == Decimal(salary)
    assert any(limit.variant == variant for limit in award.limitations)
    assert all(
        limit.variant != variant for limit in (*plain.limitations, *listed.limitations)
    )
    assert listed.period_gross == Decimal("2150.43")


def test_fundamental_pay_separates_earned_and_deferred_components() -> None:
    """March D: 1,953.87 + 100 RIA + 51.60 Table 2 + 129.11 coordination.

    The current 2,234.58 is the TFR base with irrevocable coordination.
    Art. 62 retains the fixed coordination in the thirteenth too: 2,182.98.
    """
    period = EmploymentPeriod(date(1990, 1, 1))
    roles = _COHORT | {"protected_healthcare_coordinator"}
    elements = (IndividualElement("frozen_ria", Decimal(100)),)
    march = commercio_run(
        ccnl_id=_CCNL,
        level_code="D",
        employment_period=period,
        roles=roles,
        individual_elements=elements,
    )
    thirteenth = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_CCNL,
        level_code="D",
        employment_period=period,
        roles=roles,
        individual_elements=elements,
    )
    assert march.period_gross == Decimal("2234.58")
    assert _tfr_base(march) == Decimal("2234.58")
    assert thirteenth.period_gross == Decimal("2182.98")
    assert _tfr_base(thirteenth) == Decimal("2182.98")


@pytest.mark.parametrize(
    "automatic", [False, True], ids=["documented-move", "career-passage"]
)
def test_grade_increase_absorbs_only_one_shared_amount(automatic: bool) -> None:
    """Art. 49 p. 72: D to D1 increases pay by 69.07, not twice that.

    Consume the 20 higher-duty supplement then 49.07 of the 100 superminimum.
    Pay D1 2,022.94 + residual 50.93 + preserved 50 RIA = 2,123.87, the same
    as D 1,953.87 + the original 170. Paying all on top would be 2,192.94.
    """
    prior = date(2026, 3, 1)
    promotion = None if automatic else SeniorityPromotion(date(2026, 4, 1), "D")
    fact = SeniorityFact(
        240,
        prior,
        SenioritySource.EMPLOYER_RECORDS,
        career_months=180,
        promotion=promotion,
    )
    elements = (
        IndividualElement(
            "higher_duties_monthly", Decimal(20), as_of=prior, extra_months=False
        ),
        IndividualElement("superminimo", Decimal(100), as_of=prior),
        IndividualElement("frozen_ria", Decimal(50)),
    )
    roles = frozenset({"career_health_professional"}) if automatic else frozenset()
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="D" if automatic else "D1",
        seniority=fact,
        month=4,
        roles=roles,
        individual_elements=elements,
    )
    assert result.period_gross == Decimal("2123.87")
    assert _tfr_base(result) == Decimal("2123.87")
    paid = {
        d.inputs["element"]: d.amount
        for d in result.decisions
        if d.reason_code.startswith("individual_element_")
    }
    assert paid == {
        "higher_duties_monthly": Decimal(0),
        "superminimo": Decimal("50.93"),
        "frozen_ria": Decimal(50),
    }
