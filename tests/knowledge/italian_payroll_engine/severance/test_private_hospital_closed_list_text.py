"""Joint AIOP-ARIS CCNL of 8 October 2020, Art. 73 pp. 98-99: the TFR base.

"Ai sensi dell'art. 2120, comma 2, cod. civ., le voci che rientrano nel t.f.r.
sono le seguenti": a closed list.  A month of level D is 1,953.87.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    StandbyEvent,
    StandbyKind,
)
from italian_payroll_engine.inputs import (
    ContributableHours,
    IndividualElement,
    LevelHours,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("sanita-privata-aiop-aris")
_DAY = date(2026, 3, 10)
_MONTH = Decimal("1953.87")


def _run(*events: WorkEvent, **worker: object) -> PeriodResult:
    """Run March 2026 at level D.

    Returns:
        The result of the run.
    """
    return commercio_run(
        *events,
        ccnl_id="sanita-privata-aiop-aris",
        level_code="D",
        **worker,  # type: ignore[arg-type]
    )


def _base(result: PeriodResult) -> object:
    """Read the TFR decision of the month.

    Returns:
        The base of the quota.
    """
    (decision,) = (d for d in result.decisions if d.capability == "tfr")
    return decision.inputs["base"]


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.WEEKDAY), "60.12"),
        (NightShiftEvent(_DAY, hours=Decimal(6), regular=True), "16.44"),
        (
            HolidayWorkEvent(
                date(2026, 3, 8),
                kind=HolidayWorkKind.SUNDAY,
                shifts=1,
                hours=Decimal(8),
                service="over_half_shift",
            ),
            "17.82",
        ),
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12)), "21.69"),
    ],
    ids=["overtime", "regular-night", "sunday-turn", "on-call"],
)
def test_pay_the_list_does_not_name_stays_out(event: WorkEvent, paid: str) -> None:
    """4 x 1,953.87 / 156 x 1.20; 6 x 2.74; 17.82; 21.69: paid, not in the base."""
    result = _run(event)
    assert result.period_gross == _MONTH + Decimal(paid)
    assert _base(result) == _MONTH
    assert "supplement_tfr_not_read" not in {i.code for i in result.issues}


@pytest.mark.parametrize(
    "role",
    ["radiation_risk", "healthcare_coordinator"],
)
def test_allowances_the_list_does_not_name_stay_out(role: str) -> None:
    """Radiation risk of Art. 61 a) and the revocable coordination of Art. 62."""
    result = _run(roles=frozenset({role}))
    assert result.period_gross > _MONTH
    assert _base(result) == _MONTH


def test_named_items_enter() -> None:
    """Superminimo 100.00; higher duties 16 h; the specific allowance of Art. 63."""
    personal = _run(
        individual_elements=(IndividualElement("superminimo", Decimal(100)),)
    )
    assert _base(personal) == personal.period_gross == Decimal("2053.87")
    hours = ContributableHours(Decimal(156), at_levels=(LevelHours("DS", Decimal(16)),))
    duties = _run(facts=PeriodFacts(ordinary_hours_worked=hours))
    assert duties.period_gross > _MONTH
    assert _base(duties) == duties.period_gross
    specific = _run(roles=frozenset({"specific_d_care"}))
    assert _base(specific) == specific.period_gross == Decimal("1989.59")
