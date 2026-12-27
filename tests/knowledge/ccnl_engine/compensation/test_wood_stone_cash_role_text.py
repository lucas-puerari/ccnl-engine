"""2014 signed CCNL art. 83 (wood, PDF p. 68), art. 101 (stone, p. 74).

An impiegato handling collections and payments with responsibility for errors
gets 6% of the contractual monthly minimum and contingenza (merged in the
2024 tabellare). October 2026 wood D EUR 1,674.71 x 6% = EUR 100.48;
stone 5 EUR 1,762.71 x 6% = EUR 105.76. The allowance is not due to a
worker without that role; the caller records it for qualifying impiegati.
"""

from decimal import Decimal

import pytest

from ccnl_engine import EmployerProfile, Headcount
from ccnl_engine.inputs import WorkerCategory
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


@pytest.mark.parametrize(
    ("level", "sector", "amount"),
    [("D", "legno", "100.48"), ("5", "lapidei", "105.76")],
)
def test_cash_handling_is_six_percent_for_eligible_clerk(
    level: str, sector: str, amount: str
) -> None:
    """The two sector-specific salary ladders give different amounts."""
    employer = EmployerProfile(headcount=Headcount(10), subsector=sector)
    paid = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=11,
        employer=employer,
        roles=frozenset({"maneggio_denaro"}),
    )
    ordinary = commercio_run(
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        month=11,
        employer=employer,
    )
    assert amounts(paid, "allowance_maneggio_denaro") == [Decimal(amount)]
    assert amounts(ordinary, "allowance_maneggio_denaro") == []
