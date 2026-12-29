"""Research payroll: 1996 agreement pp. 71, 79-80, 89; 2002 pp. 14, 22, 54.

The 2019-2021 agreement art. 19 p. 27 sets the top-rating increment
at no less than 30% of the average positive award, subject to the body
setting the actual award. Article 27 p. 40 instead reserves half the
salary during criminal precautionary suspension; that event is not priced
by this bundle. The 2025-2027 C3 p. 24 sets IV at EUR 31,148.85 annually
in 2026: the monthly table amount is EUR 2,595.74 after cent rounding.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.hours.inputs import LeaveHours
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import BonusEvent, NursingRestEvent
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("enti-ricerca-aran")


def _run(
    *events: BonusEvent | NursingRestEvent,
    individual_elements: tuple[IndividualElement, ...] = (),
    weekly_hours: WeeklyHours | None = None,
    full_time_weekly_hours: WeeklyHours | None = None,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="enti-ricerca-aran",
        level_code="IV",
        category=WorkerCategory.IMPIEGATO,
        individual_elements=individual_elements,
        weekly_hours=weekly_hours,
        full_time_weekly_hours=full_time_weekly_hours,
    )


def test_multiple_birth_rest_preserves_monthly_pay() -> None:
    """2002 art. 9 c. 9 p. 14: two ordinary hours double to four."""
    rest = NursingRestEvent(
        (LeaveHours(date(2026, 3, 10), Decimal(4)),), date(2025, 6, 1)
    )
    assert amounts(_run(rest), "base_salary") == [Decimal("2595.74")]
    assert amounts(_run(rest), "base_salary") == amounts(_run(), "base_salary")


def test_half_time_scales_fixed_salary_and_accessory_element() -> None:
    """2002 art. 19 c. 9 p. 22: 18/36 hours halves 2595.74 and 120."""
    element = IndividualElement("local_accessory", Decimal(120))
    full = _run(individual_elements=(element,))
    half = _run(
        individual_elements=(element,),
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert amounts(full, "base_salary") == [Decimal("2595.74")]
    assert amounts(half, "base_salary") == [Decimal("1297.87")]
    assert [
        i.amount
        for i in half.pay_items
        if getattr(i, "allowance_code", None) == "local_accessory"
    ] == [Decimal(60)]


def test_fundamental_salary_and_accessory_are_separate_items() -> None:
    """1996 art. 38 p. 89: tabellare is fundamental, award accessory."""
    result = _run(BonusEvent(date(2026, 3, 10), Decimal(90)))
    assert amounts(result, "base_salary") == [Decimal("2595.74")]
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal(90)
    ]


def test_locally_determined_top_rating_increment() -> None:
    """2024 art. 19 cc. 1-4 p. 27: 30% of EUR 300 average is EUR 90."""
    result = _run(BonusEvent(date(2026, 3, 10), Decimal(90)))
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal(90)
    ]


def test_preserved_allowances_and_appointed_position() -> None:
    """2002 art. 57 bis p. 54; 1996 arts. 40, 46 pp. 71, 80.

    Employer records EUR 40 legacy personal, EUR 75 non-absorbed
    former-director personal and EUR 86.08 monthly appointed position
    (EUR 1,032.91 yearly, rounded to cents for a monthly pay).
    """
    elements = (
        IndividualElement("legacy_1989", Decimal(40), absorbable=False),
        IndividualElement("former_director", Decimal(75), absorbable=False),
        IndividualElement("appointed_position", Decimal("86.08"), extra_months=False),
    )
    result = _run(individual_elements=elements)
    assert {
        getattr(i, "allowance_code", ""): i.amount
        for i in result.pay_items
        if getattr(i, "allowance_code", None) in {e.code for e in elements}
    } == {
        "legacy_1989": Decimal(40),
        "former_director": Decimal(75),
        "appointed_position": Decimal("86.08"),
    }


def test_external_project_fund_award_is_employer_supplied() -> None:
    """2006 art. 19, collection p. 88: EUR 450 net allocation paid as award."""
    result = _run(BonusEvent(date(2026, 3, 12), Decimal(450)))
    assert [d.amount for d in result.decisions if d.capability == "bonus"] == [
        Decimal(450)
    ]
