"""2014 signed CCNL art. 46 PDF p. 45, wood only.

Wood D, January 2026: 1,639.71 / 174 x 100 hours x 5% = EUR 47.12
of profit. With EUR 10 paid, EUR 37.12 must be topped up. No 5% wood
minimum may be applied to the stone level 5.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import PieceworkEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def test_wood_piecework_floor_not_stone() -> None:
    """The worker states the hours and the EUR 10 profit actually earned."""
    event = PieceworkEvent(date(2026, 1, 15), Decimal(100), Decimal(10))

    def earned(level: str, subsector: str) -> Decimal:
        result = commercio_run(
            event,
            month=1,
            employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
        return sum(
            (
                e.amount
                for e in result.pay_items
                if e.item_id.endswith("_piecework_minimum")
            ),
            Decimal(0),
        )

    assert earned("D", "legno") == Decimal("37.12")
    assert earned("5", "lapidei") == Decimal(0)
