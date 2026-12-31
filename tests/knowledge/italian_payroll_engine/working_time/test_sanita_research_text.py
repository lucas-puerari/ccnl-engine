"""Table 2b (PDF p. 107) and signed research section, Arts. 4-6 and 13."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import BonusEvent, OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("sanita-aran")

_COLLABORATOR = "COLLABORATORE_RICERCA_SANITARIA"
_RESEARCHER = "RICERCATORE_SANITARIO"


def _research_run(
    level: str,
    *events: BonusEvent | OvertimeEvent,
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
