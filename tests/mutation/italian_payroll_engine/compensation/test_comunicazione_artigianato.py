"""Comunicazione artigianato: PMI tables, quadri allowance and trasferta cap.

Verbale integrativo of 25 November 2024 (pp. 2-3): level 4 from 1 November
2026 is 1,848.56 in the artisan table, 1,867.56 in the PMI one.  Art. 71:
the indennità di funzione of 51.65 absorbs the absorbable superminimo up to
half of it, 25.82: a superminimo of 40 leaves 25.83, one of 10 leaves 41.65.
Art. 53: 10.00 a trasferta day, at most ten days a month: blocks of 6, 6
and 2 days pay 60.00, 40.00 and nothing.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import EmployerProfile, Employment, Headcount
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WorkerCategory
from italian_payroll_engine.variable_pay.travel.models import TravelTerms
from italian_payroll_engine.variable_pay.travel.rules import capped
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.legal_scenario

_CCNL = "comunicazione-artigianato-confartigianato"
_DAY = date(2026, 11, 1)


def _november(
    level: str,
    *,
    subsector: str | None = None,
    events: tuple[WorkEvent, ...] = (),
    elements: tuple[IndividualElement, ...] = (),
    month: int = 11,
) -> PeriodResult:
    employment = Employment(
        ccnl_id=_CCNL,
        level_code=level,
        category=WorkerCategory.IMPIEGATO if level != "1A" else None,
        seniority=new_hire(),
        pension_fund=NoPensionFund(),
        contract_type=Permanent(),
        roles=frozenset(),
        individual_elements=elements,
    )
    return regular_period(
        employment=employment,
        month=month,
        current_year=employment_only(),
        employer=EmployerProfile(
            provincial_pay_element=False, headcount=Headcount(10), subsector=subsector
        ),
        events=events,
    )


def _amounts(result: PeriodResult, prefix: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(prefix)]


@pytest.mark.parametrize(
    ("subsector", "minimum"),
    [(None, "1848.56"), ("pmi", "1867.56")],
    ids=["artigiana", "pmi"],
)
def test_the_pmi_table(subsector: str | None, minimum: str) -> None:
    """The PMI table of the verbale for an employer of sub-sector 'pmi'."""
    result = _november("4", subsector=subsector)

    assert _amounts(result, "base_salary_") == [Decimal(minimum)]


@pytest.mark.census("comunicazione-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("element", "allowance"),
    [
        (None, "51.65"),
        (
            IndividualElement("superminimo", Decimal(40), absorbable=True, as_of=_DAY),
            "25.83",
        ),
        (IndividualElement("superminimo", Decimal(40)), "51.65"),
        (
            IndividualElement("superminimo", Decimal(10), absorbable=True, as_of=_DAY),
            "41.65",
        ),
    ],
    ids=["none", "half", "not_absorbable", "below_half"],
)
def test_the_quadri_allowance_absorbs_half(
    element: IndividualElement | None, allowance: str
) -> None:
    """Art. 71: 'fino a concorrenza del 50% di tale importo'."""
    result = _november("1A", elements=() if element is None else (element,))

    assert _amounts(result, "allowance_IND_FUN_") == [Decimal(allowance)]


@pytest.mark.parametrize("subsector", [None, "pmi"], ids=["artigiana", "pmi"])
@pytest.mark.census("comunicazione-artigianato-confartigianato")
@pytest.mark.parametrize(
    ("element", "july", "august"),
    [
        (None, "0.00", "51.65"),
        (
            IndividualElement(
                "superminimo", Decimal(40), absorbable=True, as_of=date(2026, 8, 1)
            ),
            "0.00",
            "25.83",
        ),
    ],
    ids=["none", "absorbed"],
)
def test_the_quadri_allowance_starts_in_august(
    subsector: str | None, element: IndividualElement | None, july: str, august: str
) -> None:
    """Zero until 1 August 2026, then 51.65: every month is paid.

    January and July pay a zero allowance with nothing to absorb; August
    pays the 51.65 less the absorbed half when a superminimo stated on 1
    August absorbs it (25.82 absorbed, 25.83 paid).
    """
    elements = () if element is None else (element,)
    paid = {
        month: _amounts(
            _november("1A", subsector=subsector, elements=elements, month=month),
            "allowance_IND_FUN_",
        )
        for month in (1, 7, 8)
    }

    assert sum(paid[1], Decimal(0)) == sum(paid[7], Decimal(0)) == Decimal(july)
    assert paid[8] == [Decimal(august)]


def test_level_1a_is_the_quadri() -> None:
    """Art. 24: 'Profili: quadri'."""
    level = load_ccnl(_CCNL).level_by_code("1A")

    assert level.category is WorkerCategory.QUADRO


def _trip(day: int, days: int, amount: Decimal | None = None) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 11, day),
        days,
        True,
        "none",
        distance_km=Decimal(60),
        tfr_base="none",
        daily_amount=amount,
    )


@pytest.mark.census("comunicazione-artigianato-confartigianato")
def test_the_trasferta_stops_at_ten_days_a_month() -> None:
    """Six, six and two days: 60.00, 40.00 and nothing."""
    result = _november("4", events=(_trip(3, 6), _trip(17, 6), _trip(25, 2)))

    assert _amounts(result, "2026-11-regular_evt") == [
        Decimal("60.00"),
        Decimal("40.00"),
        Decimal("0.00"),
    ]


def test_a_stated_amount_is_not_capped() -> None:
    """The caller's daily amount is paid on every day it states."""
    result = _november("4", events=(_trip(3, 10), _trip(17, 2, Decimal("10.00"))))

    assert _amounts(result, "2026-11-regular_evt") == [
        Decimal("100.00"),
        Decimal("20.00"),
    ]


def test_an_absorption_share_needs_the_absorption() -> None:
    """``absorbed_share`` caps an absorption the allowance must have."""
    allowance = load_ccnl(_CCNL).level_by_code("1A").fixed_allowances[0]

    with pytest.raises(ValidationError, match="narrowed absorption"):
        Allowance.model_validate(
            allowance.model_dump()
            | {
                "absorbed_by_individual_excess": False,
                "absorbed_by_absorbable_only": False,
            }
        )


def test_a_copied_event_is_found_by_equality() -> None:
    """An event equal to one of the run counts the days of those before it."""
    rules = load_ccnl(_CCNL).work_rules
    assert rules is not None
    first, second = _trip(3, 8), _trip(17, 6)
    terms = TravelTerms(rules.travel_allowance, _CCNL, events=(first, second))

    paid, daily = capped(replace(second), terms, Decimal(10))
    alone, _ = capped(_trip(20, 12), terms, Decimal(10))

    assert (paid.days, daily) == (2, Decimal(10))
    assert alone.days == 10
