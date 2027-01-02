"""ANASTE art. 46 c. 23: the thirteenth of a compulsory maternity leave.

CCNL ANASTE 2026-2028, PDF p. 51: the rateo of a month the compulsory
maternity leave alone makes accrue is paid at 20%.  Level 4, 1,602.10 a month,
leave from January to March 2026: nine months whole and three at 20%,
1,602.10 x 9.6 / 12 = 1,281.68.
"""

from __future__ import annotations

from calendar import monthrange
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)


@pytest.mark.census("istituzioni-servizi-socio-assistenziali-anaste")
def test_the_months_on_leave_weigh_a_fifth() -> None:
    """The December thirteenth of a year with three months on leave."""
    worker = replace(
        commercio_l4(),
        ccnl_id="istituzioni-servizi-socio-assistenziali-anaste",
        weekly_hours=WeeklyHours(Decimal(38)),
        full_time_weekly_hours=WeeklyHours(Decimal(38)),
    )
    leave = {
        month: replace(
            RESIDENT_ALGHERO,
            events=(
                MaternityLeaveEvent(
                    date(2026, month, 1),
                    date(2026, month, monthrange(2026, month)[1]),
                ),
            ),
        )
        for month in (1, 2, 3)
    }
    results = PayrollEngine.bundled().calculate_competence_year(
        year(worker, periods=leave)
    )
    (thirteenth,) = (
        r
        for r in results.period_results
        if r.run is not None and r.run.run_id == "2026-12-thirteenth"
    )

    assert thirteenth.period_gross == Decimal("1281.68")
