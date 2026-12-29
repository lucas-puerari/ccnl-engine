"""2014 signed CCNL: wood art. 89 p. 70, stone art. 97 p. 73.

Both cap a fine at three hours of base salary. Wood D in January 2026:
EUR 1,639.71 / 174 * 3 = EUR 28.27. Stone 5: EUR 1,718.71 / 174 * 3 = EUR 29.63.
The requested EUR 50 is withheld only up to the cap, not from gross pay.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.events import DisciplinaryFineEvent
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("subsector", "level", "cap"),
    [("legno", "D", "28.27"), ("lapidei", "5", "29.63")],
)
def test_fine_stops_at_three_hours_of_base_salary(
    subsector: str, level: str, cap: str
) -> None:
    """The fine is a net deduction, subject to each sector's own art. 89/97."""
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 1, 15), Decimal(50)),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=subsector),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert amounts(result, "disciplinary_fine") == [Decimal(cap)]


def test_stone_fine_below_three_hour_ceiling_takes_proposed_amount() -> None:
    """Art. 97 p. 73: EUR 20 below 3 x 1718.71 / 174 stays EUR 20."""
    result = commercio_run(
        DisciplinaryFineEvent(date(2026, 1, 15), Decimal(20)),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    assert amounts(result, "disciplinary_fine") == [Decimal("20.00")]
