"""Mission allowance and approved refunds of the civil police.

D.P.R. 57/2022 art. 9 p. 38: 24.00 euro for 24 hours, so 1.00 an hour
(L. 836/1973 art. 3).  From eight hours the meals are refunded and the
measures are paid at 40% (D.P.R. 147/1990 art. 8 c. 3, D.P.R. 359/1996
art. 6, D.P.R. 51/2009 art. 13 c. 8): 0.40 an hour, 9.60 for 24 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import DocumentedRefund, TravelAllowanceEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_D = Decimal
_DAY = date(2026, 3, 10)
_NEXT = date(2026, 3, 11)


def _run(*events: TravelAllowanceEvent) -> PeriodResult:
    return commercio_run(
        *events, ccnl_id="forze-polizia-ordinamento-civile", level_code="AGENTE"
    )


def _added(*events: TravelAllowanceEvent) -> Decimal:
    return _run(*events).paid_gross - _run().paid_gross


@pytest.mark.parametrize(
    ("hours", "pay"),
    [
        pytest.param("3.5", "0", id="under-four-hours"),
        pytest.param("4", "4.00", id="four"),
        pytest.param("6.25", "6.00", id="fraction-dropped"),
        pytest.param("6.5", "7.00", id="half-hour-is-a-whole-one"),
        pytest.param("7.75", "8.00", id="last-whole-rate"),
        pytest.param("8", "3.20", id="eight-at-forty-percent"),
        pytest.param("12", "4.80", id="twelve"),
        pytest.param("23.75", "9.60", id="rounded-to-twenty-four"),
        pytest.param("24", "9.60", id="a-whole-day"),
    ],
)
def test_mission_hours(hours: str, pay: str) -> None:
    """4 x 1.00; 6.25 is 6, 6.5 is 7; 8 x 0.40 = 3.20; 24 x 0.40 = 9.60."""
    event = TravelAllowanceEvent(_DAY, 1, True, "none", mission_hours=_D(hours))
    assert _added(event) == _D(pay)


@pytest.mark.parametrize(
    ("left", "pay"),
    [
        pytest.param(
            TravelAllowanceEvent(_NEXT, 1, True, "none", mission_hours=_D(12)),
            "14.40",
            id="second-event",
        ),
        pytest.param(
            TravelAllowanceEvent(_NEXT, 1, True, "none", daily_amount=_D("2.40")),
            "12.00",
            id="stated",
        ),
    ],
)
def test_the_hours_past_whole_days_stay_at_forty_percent(
    left: TravelAllowanceEvent, pay: str
) -> None:
    """36 hours: 36 x 0.40 = 14.40; 30 hours: 30 x 0.40 = 12.00.

    The bands under eight hours are for a whole mission that short: six hours
    left after a day are stated, 6 x 0.40 = 2.40, and not read on them.
    """
    whole = TravelAllowanceEvent(_DAY, 1, True, "none", mission_hours=_D(24))
    assert _added(whole, left) == _D(pay)


@pytest.mark.parametrize(
    ("code", "total"),
    [
        pytest.param("mission_meal", "61.10", id="two-meals"),
        pytest.param("transfer_rent", "775", id="rent"),
        pytest.param("transfer_storage", "1000", id="storage"),
    ],
)
def test_approved_expenses_are_refunded(code: str, total: str) -> None:
    """D.P.R. 57/2022 art. 9 c. 1 b p. 38 and art. 23 c. 1 p. 43, at the limit."""
    event = TravelAllowanceEvent(
        _DAY,
        1,
        True,
        "none",
        documented_refund=DocumentedRefund(code, _D(total), _D(total)),
    )
    result = _run(event)
    assert _added(event) == _D(total)
    assert result.contribution_breakdown == _run().contribution_breakdown
