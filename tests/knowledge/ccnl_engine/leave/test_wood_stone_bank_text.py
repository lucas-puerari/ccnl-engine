"""2014 signed CCNL art. 33 p. 34 and art. 34 bis p. 35.

Eight hours of weekday overtime at 28% earn 8 x (1 + 28%) x (1 + 4%)
= 10.6496 hours of paid rest, in place of immediate pay. The two sectors
keep separate hour banks; the worker's signed opt-in is the banked flag.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PeriodResult
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.events import OvertimeEvent
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.leave.types import LeaveBucket
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _bank(level: str, subsector: str) -> None:
    employer = EmployerProfile(headcount=Headcount(20), subsector=subsector)

    def run(*events: OvertimeEvent) -> PeriodResult:
        return commercio_run(
            *events,
            month=1,
            employer=employer,
            ccnl_id="legno-lapidei-artigianato-confartigianato",
            level_code=level,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )

    ordinary = run()
    result = run(OvertimeEvent(date(2026, 1, 15), Decimal(8), banked=True))
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("10.6496")
    assert result.period_gross == ordinary.period_gross


def test_wood_individual_bank() -> None:
    """Art. 33 p. 34: the wood D worker elects to rest 10.6496 hours."""
    _bank("D", "legno")


def test_stone_individual_bank() -> None:
    """Art. 34 bis p. 35: stone 5 also rests 10.6496 hours."""
    _bank("5", "lapidei")
