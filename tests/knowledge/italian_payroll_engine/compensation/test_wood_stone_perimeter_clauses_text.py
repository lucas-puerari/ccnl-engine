"""Worked wood pay cases from the 2018 renewal, pages 11, 19-21."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_EMPLOYER = EmployerProfile(headcount=Headcount(20), subsector="legno")


def _run(
    *events: OvertimeEvent,
    level: str = "D",
    employer: EmployerProfile = _EMPLOYER,
    individual_elements: tuple[IndividualElement, ...] = (),
    contract_type: Permanent | None = None,
    month: int = 1,
    hired: date = date(2025, 1, 1),
) -> PeriodResult:
    """Price a January 2026 wood operative with caller-attested facts.

    Returns:
        The calculated payroll period.
    """
    return commercio_run(
        *events,
        month=month,
        employer=employer,
        ccnl_id=_ID,
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(hired),
        individual_elements=individual_elements,
        contract_type=contract_type or Permanent(),
    )


def test_flexible_last_eight_hours_not_cumulative() -> None:
    """Eight hours 97-104 cost 1639.71 / 174 x 8 x 18%, not 18% plus overtime."""
    flex = OvertimeEvent(
        date(2026, 1, 15),
        Decimal(8),
        kind=OvertimeKind.MULTIWEEK,
        yearly_overtime_hours_before=Decimal(96),
    )
    ordinary = _run().period_gross
    assert _run(flex).period_gross - ordinary == Decimal("13.57")


def test_certified_language_course_changes_declared_grade() -> None:
    """After a deposited certificate the employer reports E instead of F."""
    # January hire, certificate deposited in June: grade E from July.
    june = _run(level="F", month=6, hired=date(2026, 1, 1))
    july_f = _run(level="F", month=7, hired=date(2026, 1, 1))
    july_e = _run(level="E", month=7, hired=date(2026, 1, 1))
    assert june.period_gross == july_f.period_gross
    assert july_e.period_gross - july_f.period_gross == Decimal("93.83")


def test_reinsertion_retains_premiums_and_substitute_allowance() -> None:
    """An attested reinsertion hire keeps its actual-work premium and canteen cash."""
    event = OvertimeEvent(date(2026, 1, 15), Decimal(1), hourly_rate=Decimal("9.42"))
    benefit = (IndividualElement("canteen_substitute", Decimal(30)),)
    reinsertion = Permanent(entry_pay=True, entry_pay_clause="reinsertion")
    ordinary = _run(level="B", contract_type=reinsertion).period_gross
    paid = _run(
        event,
        level="B",
        contract_type=reinsertion,
        individual_elements=benefit,
    )
    assert paid.period_gross - ordinary == Decimal("42.06")


def test_direct_bilateral_benefit_is_additional_to_ear() -> None:
    """The employer states a due benefit separately from the fixed alternative EAR."""
    employer = EmployerProfile(
        headcount=Headcount(20),
        subsector="legno",
        contractual_funds=frozenset({"sanarti"}),
    )
    base = _run(employer=employer).period_gross
    welfare = (IndividualElement("bilateral_welfare", Decimal(40)),)
    paid = _run(employer=employer, individual_elements=welfare)
    assert paid.period_gross - base == 40


def test_bilateral_ear_excluded_from_tfr() -> None:
    """EUR 30 monthly EAR increases gross but not the TFR pay base."""
    enrolled = EmployerProfile(
        headcount=Headcount(20),
        subsector="legno",
        contractual_funds=frozenset({"sanarti", "ebna"}),
    )
    unenrolled = EmployerProfile(
        headcount=Headcount(20),
        subsector="legno",
        contractual_funds=frozenset({"sanarti"}),
    )
    with_fund = _run(employer=enrolled)
    with_ear = _run(employer=unenrolled)
    assert with_ear.period_gross - with_fund.period_gross == 30
    # The EAR adds no TFR pay base; the remaining EUR 0.15 difference
    # is the statutory 0.5% INPS contribution deduction on EUR 30.
    ear_tfr = [i.amount for i in with_ear.pay_items if i.item_id.startswith("tfr_")]
    fund_tfr = [i.amount for i in with_fund.pay_items if i.item_id.startswith("tfr_")]
    assert ear_tfr == [fund_tfr[0] - Decimal("0.15")]
