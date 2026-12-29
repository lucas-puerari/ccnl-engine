"""2014 signed CCNL art. 38 PDF p. 36, wood only.

October 2026 wood D 40-hour tabellare is EUR 1,674.71. The normal
50-hour discontinuous salary is 1,674.71 / 174 x 217.5 = EUR 2,093.39:
EUR 418.68 more than 40 hours. The same wood role must not change stone.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_discontinuous_50_hour_pay_and_stone_isolation() -> None:
    """The caller states the actual 50-hour normal week and wood duties."""

    def gross(level: str, subsector: str, *, discontinuous: bool) -> Decimal:
        return commercio_run(
            month=10,
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 10, 1)),
            weekly_hours=WeeklyHours(Decimal(50 if discontinuous else 40)),
            full_time_weekly_hours=WeeklyHours(Decimal(50 if discontinuous else 40)),
            roles=frozenset({"discontinuo_legno"}) if discontinuous else frozenset(),
        ).period_gross

    assert gross("D", "legno", discontinuous=True) - gross(
        "D", "legno", discontinuous=False
    ) == Decimal("418.68")
    assert gross("5", "lapidei", discontinuous=True) == gross(
        "5", "lapidei", discontinuous=False
    )
