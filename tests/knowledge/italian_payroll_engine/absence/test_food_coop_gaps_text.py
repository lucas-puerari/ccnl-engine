"""Food cooperatives, signed base pp. 48 and 82 and renewal p. 49."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import AbsenceEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import Permanent
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.decision.models import CalculationDecision

_AGREEMENT = "alimentaristi-cooperative-e016"
_DAY = date(2026, 3, 10)
pytestmark = pytest.mark.census("alimentaristi-cooperative-e016")


def _run(
    event: AbsenceEvent | WorkInjuryEvent,
    *,
    category: WorkerCategory,
    sugar: bool = False,
) -> PeriodResult:
    return regular_period(
        employment=Employment(
            ccnl_id=_AGREEMENT,
            level_code="3A",
            category=category,
            contract_type=Permanent(),
        ),
        employer=replace(
            EMPLOYER,
            subsector="saccarifero" if sugar else None,
            second_level_premium=True,
        ),
        month=3,
        events=(event,),
    )


def _injury(category: WorkerCategory, *, sugar: bool = False) -> CalculationDecision:
    accident = WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13))
    (decision,) = [
        d
        for d in _run(accident, category=category, sugar=sugar).decisions
        if d.capability == "workplace_injury"
    ]
    return decision


def test_ordinary_net_injury() -> None:
    """3 x EUR 2378.26/26 = 274.41; direct INAIL is grossed up against EUR 91.47."""
    injury = _injury(WorkerCategory.OPERAIO)
    assert injury.inputs["carenza"] == Decimal("274.41")
    # EUR 2378.26 / 173 x 40/6 x 14/12 x 60% = EUR 64.15.
    assert injury.inputs["indemnity"] == Decimal("64.15")
    assert injury.inputs["indemnity_advanced"] == "no"
    assert injury.inputs["integration"] == Decimal("20.60")
    assert _injury(WorkerCategory.IMPIEGATO).inputs["integration"] == Decimal(0)


@pytest.mark.parametrize(
    "category",
    [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO],
    ids=["operaio", "impiegato"],
)
def test_sugar_gross_injury(category: WorkerCategory) -> None:
    """The sugar protocol gives EUR 91.47 gross less EUR 64.15, or EUR 27.33."""
    injury = _injury(category, sugar=True)
    assert injury.inputs["carenza"] == Decimal("274.41")
    assert injury.inputs["integration"] == Decimal("27.33")


def test_hourly_absence_and_day_gate() -> None:
    """Actual missing hours: EUR 2378.26 / 173 x 8 = 109.98, not EUR 91.47."""
    category = WorkerCategory.OPERAIO
    hourly = _run(AbsenceEvent(_DAY, Decimal(8)), category=category)
    assert hourly.unpaid_absence_deduction == Decimal("109.98")
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        _run(AbsenceEvent(_DAY, Decimal(8), working_days=1), category=category)
