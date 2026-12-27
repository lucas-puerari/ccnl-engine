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
from ccnl_engine.working_time.inputs import OvertimeKind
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


def test_wood_weekday_41_to_44_bank_declared_default() -> None:
    """Arts. 27 p. 31 and 33 p. 34: 25% applies to weekly hours 41-44."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 15),
            Decimal(4),
            kind=OvertimeKind.WEEKDAY,
            weekly_hours_before=Decimal(40),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("5.3248")  # untiered default: 4 x 1.3312
    assert Decimal(8) * (Decimal("1.3312") - Decimal("1.30")) == Decimal("0.2496")
    assert (Decimal("0.2496") * Decimal("1639.71") / 174).quantize(
        Decimal("0.01")
    ) == Decimal("2.35")


def test_stone_sixth_day_bank_declared_default() -> None:
    """Art. 29 bis pp. 32 and 34 bis p. 35: 28% first, 50% later."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 17),
            Decimal(1),
            kind=OvertimeKind.SATURDAY,
            multiplier=Decimal("1.28"),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("1.56")
    assert Decimal("1.28") * Decimal("1.04") == Decimal("1.3312")
    assert ((bank.accrued - Decimal("1.3312")) * Decimal("1628.71") / 174).quantize(
        Decimal("0.01")
    ) == Decimal("2.14")


def test_wood_night_holiday_bank_sixty_percent() -> None:
    """Art. 29 p. 32: 'lavoro straordinario festivo notturno 60%'."""
    result = commercio_run(
        OvertimeEvent(
            date(2026, 1, 15),
            Decimal(1),
            kind=OvertimeKind.NIGHT_HOLIDAY,
            multiplier=Decimal("1.60"),
            banked=True,
        ),
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )
    (bank,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.BANCA_ORE)
    assert bank.accrued == Decimal("1.664")  # 1 x (1 + .60) x (1 + .04)
    assert (bank.accrued - Decimal("1.56")) * Decimal("1639.71") / 174 > Decimal("0.98")
