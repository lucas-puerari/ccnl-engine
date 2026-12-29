"""2018 renewal art. 30 PDF p. 11: wood D, January 2026.

Eight flexible hours crossing 80: 1639.71 / 174 x (4 x 10% + 4 x 15%)
= EUR 9.42. Crossing 96: 1639.71 / 174 x (4 x 15% + 4 x 18%)
= EUR 12.44. Ordinary wages remain unchanged during compensatory rest.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_flexibility_tiers() -> None:
    """Four hours in each adjacent tier are priced separately."""
    employer = EmployerProfile(headcount=Headcount(20), subsector="legno")

    def gross(*events: OvertimeEvent) -> Decimal:
        return commercio_run(
            *events,
            month=1,
            employer=employer,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code="D",
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ).period_gross

    def event(before: int) -> OvertimeEvent:
        return OvertimeEvent(
            date(2026, 1, 15),
            Decimal(8),
            kind=OvertimeKind.MULTIWEEK,
            yearly_overtime_hours_before=Decimal(before),
        )

    ordinary = gross()
    assert gross(event(76)) - ordinary == Decimal("9.42")
    assert gross(event(92)) - ordinary == Decimal("12.44")
