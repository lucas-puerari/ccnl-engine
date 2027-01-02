"""Night, holiday, rest day and turn allowances of the civil police."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("forze-polizia-ordinamento-civile")
_D = Decimal
_DAY = date(2026, 3, 10)


def _added(*events: WorkEvent, month: int = 3) -> Decimal:
    worker = {"ccnl_id": "forze-polizia-ordinamento-civile", "level_code": "AGENTE"}
    return (
        commercio_run(*events, month=month, **worker).paid_gross
        - commercio_run(month=month, **worker).paid_gross
    )


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        pytest.param(NightShiftEvent(_DAY, hours=_D(6)), "25.80", id="night"),
        pytest.param(
            HolidayWorkEvent(date(2026, 4, 25), hours=_D(6), shifts=1),
            "14.00",
            id="holiday",
        ),
        pytest.param(
            HolidayWorkEvent(
                date(2026, 5, 1), hours=_D(6), shifts=1, service="super_holiday"
            ),
            "40.00",
            id="main-holiday",
        ),
        pytest.param(
            HolidayWorkEvent(
                _DAY, hours=_D(6), shifts=1, kind=HolidayWorkKind.REST_DAY
            ),
            "12.00",
            id="rest-day",
        ),
    ],
)
def test_presence_allowances(event: WorkEvent, pay: str) -> None:
    """D.P.R. 57/2022 art. 14 p. 41: 6 x 4.30 = 25.80 and 14.00; art. 10 p. 39: 12.00.

    D.P.R. 164/2002 art. 12 c. 2: 40.00 on 1 May, in place of the 14.00
    (D.P.R. 254/1999 art. 12 c. 2, "in luogo dell'indennità festiva").
    """
    assert _added(event, month=event.event_date.month) == _D(pay)
