"""Table 2b (PDF p. 107) and signed research section, Arts. 4-6 and 13."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.agreement.validity.rules import SeriesGapError
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import (
    BonusEvent,
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_COLLABORATOR = "COLLABORATORE_RICERCA_SANITARIA"
_RESEARCHER = "RICERCATORE_SANITARIO"


def _research_run(
    level: str,
    *events: WorkEvent,
    role: str | None = None,
    differential: bool = False,
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset() if role is None else frozenset({role}),
        individual_elements=(IndividualElement("dep", Decimal("92.31")),)
        if differential
        else (),
    )


@pytest.mark.parametrize(
    ("level", "tabular", "gross"),
    [(_COLLABORATOR, "2076.58", "2174.27"), (_RESEARCHER, "2228.70", "2343.30")],
    ids=["collaborator", "researcher"],
)
def test_research_tabular_and_basic_function_pay(
    level: str, tabular: str, gross: str
) -> None:
    """Annual tabular over 12, 1,000 or 1,200 over 13, plus 1% advance."""
    result = _research_run(level)
    assert [
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    ] == [Decimal(tabular)]
    assert gross_before_public_tfr(result) == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "role", "gross"),
    [
        (_COLLABORATOR, "research_support_medium", "2405.04"),
        (_RESEARCHER, "research_junior", "2604.91"),
    ],
    ids=["support-medium", "research-junior"],
)
def test_research_assignment_replaces_basic_pay(
    level: str, role: str, gross: str
) -> None:
    """Use 4,000/13 or 4,601/13 instead of the basic assignment."""
    assert gross_before_public_tfr(_research_run(level, role=role)) == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "role", "differential", "overtime"),
    [
        (_COLLABORATOR, None, True, "17.32"),
        (_RESEARCHER, None, False, "0"),
        (_COLLABORATOR, "research_support_medium", False, "0"),
    ],
    ids=["support-base", "researcher", "support-medium"],
)
def test_research_overtime_dep_and_exclusions(
    level: str, role: str | None, differential: bool, overtime: str
) -> None:
    """One 15% hour is (2,076.58 + 1,200/13) x 13/12 / 156 x 1.15."""
    event = OvertimeEvent(date(2026, 3, 10), Decimal(1))
    result = _research_run(level, event, role=role, differential=differential)
    assert sum(
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ) == Decimal(overtime)
    if differential:
        assert gross_before_public_tfr(result) == Decimal("2283.90")


def test_research_performance_posts_only_awarded_pay() -> None:
    """Art. 17 c. 2 d: an institute award of EUR 150 raises gross to 2,493.30."""
    award = BonusEvent(date(2026, 3, 10), Decimal(150))
    result = _research_run(_RESEARCHER, award)
    assert gross_before_public_tfr(result) == Decimal("2493.30")


_TUESDAY = date(2026, 3, 10)
_NIGHT = NightShiftEvent(_TUESDAY, hours=Decimal(8))
_HOLIDAY = HolidayWorkEvent(date(2026, 4, 6), hours=Decimal(6))
_SHIFT = ShiftWorkEvent(_TUESDAY, kind=ShiftKind.DAY, shifts=10)


@pytest.mark.parametrize("level", [_COLLABORATOR, _RESEARCHER])
@pytest.mark.parametrize(
    ("event", "amount"),
    [(_NIGHT, "32.00"), (_HOLIDAY, "15.30"), (_SHIFT, "20.70")],
    ids=["night", "holiday", "shift"],
)
def test_research_night_holiday_and_shift_allowances(
    level: str, event: WorkEvent, amount: str
) -> None:
    """2022-2024 Art. 67 cc. 2-4, PDF p. 92: "tutti i ruoli e [...] tutte le aree".

    Declared reading: it replaces the Art. 106 the research section excluded.
    8 hours x 4.00 = 32.00; 6 x 2.55 = 15.30; 10 days x 2.07 = 20.70.
    """
    result = commercio_run(
        event,
        ccnl_id="sanita-aran",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=event.event_date.month,
    )
    assert sum(
        item.amount for item in result.pay_items if "_evt0" in item.item_id
    ) == Decimal(amount)


def test_research_allowances_start_with_the_2025_signature() -> None:
    """Research section Art. 19 c. 1 g, PDF p. 29: Capo III, hence Art. 106, is out."""
    rules = load_ccnl("sanita-aran").work_rules
    assert rules is not None
    supplements = rules.time_supplements
    assert supplements is not None
    bands = [b for b in supplements.supplement_bands if _RESEARCHER in b.levels]
    signed = date(2025, 10, 28)
    for band in bands:
        with pytest.raises(SeriesGapError, match="not_applicable"):
            band.rate.value_at(date(2025, 10, 27))
    assert {band.code: band.rate.value_at(signed) for band in bands} == {
        "RESEARCH_U_NIGHT_0": Decimal("4.00"),
        "RESEARCH_U_HOLIDAY_1": Decimal("2.55"),
        "RESEARCH_U_HOLIDAY_COMPENSATORY_REST_2": Decimal("2.55"),
        "RESEARCH_U_DAY_SHIFT_3": Decimal("2.07"),
        "RESEARCH_U_NIGHT_SHIFT_4": Decimal("2.07"),
    }


def test_elevated_qualification_has_the_night_but_not_the_shift() -> None:
    """Art. 67 c. 2, PDF p. 92: "con esclusione dell'area [...] elevata"."""
    level = "ELEVATA_QUALIFICAZIONE"
    result = _research_run(level, _NIGHT)
    assert sum(
        item.amount for item in result.pay_items if "_evt0" in item.item_id
    ) == Decimal("32.00")
    with pytest.raises(MissingRuleError, match="day_shift"):
        _research_run(level, _SHIFT)
