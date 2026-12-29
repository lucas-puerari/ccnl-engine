"""2014 CCNL art. 53 p. 51 and art. 30 bis p. 33, January 2026.

Eight wood D hours: 1639.71 / 174 x 8 = 75.39; supplementary 10%
adds 7.54, total EUR 82.93. Eight relocated hours at 8% add EUR 6.03
only. Stone 5 flexibility: 1718.71 / 174 x 8 x 10% = EUR 7.90;
compensatory rest replaces the normal hours, which are not paid twice.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _difference(level: str, kind: OvertimeKind) -> Decimal:
    employer = EmployerProfile(
        headcount=Headcount(20), subsector="legno" if level == "D" else "lapidei"
    )

    def gross(*events: OvertimeEvent) -> Decimal:
        return commercio_run(
            *events,
            month=1,
            employer=employer,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            weekly_hours=WeeklyHours(Decimal(20))
            if kind != OvertimeKind.MULTIWEEK
            else None,
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ).period_gross

    return gross(OvertimeEvent(date(2026, 1, 15), Decimal(8), kind=kind)) - gross()


def test_wood_supplementary_hours() -> None:
    """Art. 53 c: ordinary hour plus ten percent on its hourly pay."""
    assert _difference("D", OvertimeKind.SUPPLEMENTARY) == Decimal("82.93")


def test_wood_relocated_hours() -> None:
    """Art. 53 b: the hour is already paid, only 8% is added."""
    assert _difference("D", OvertimeKind.ELASTIC_PLACEMENT) == Decimal("6.03")


def test_stone_supplementary_hours() -> None:
    """Art. 53 c: 1718.71 / 174 x 8 x 1.10 = EUR 86.92."""
    assert _difference("5", OvertimeKind.SUPPLEMENTARY) == Decimal("86.92")


def test_stone_relocated_hours() -> None:
    """Art. 53 b: 1718.71 / 174 x 8 x 0.08 = EUR 6.32."""
    assert _difference("5", OvertimeKind.ELASTIC_PLACEMENT) == Decimal("6.32")


def test_stone_flexible_week() -> None:
    """Art. 30 bis: 10% alone on the stone hourly pay, up to 88 hours."""
    assert _difference("5", OvertimeKind.MULTIWEEK) == Decimal("7.90")
