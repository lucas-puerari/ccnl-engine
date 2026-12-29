"""FSBA regulation arts. 1 and 3 pp. 1-2; INPS circ. 76/2022 p. 7.

The craft employers (CSC 4, code 7B) are bound to FSBA; a small or medium
firm INPS puts in the industria is not. The stone-working CIGO replaces it.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodResult
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, TaxSector, WorkerCategory
from italian_payroll_engine.regime.models import EmployerActivity
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _run(sector: TaxSector | None = None, *, stone: bool = False) -> PeriodResult:
    return commercio_run(
        month=1,
        employer=EmployerProfile(
            headcount=Headcount(15),
            subsector="lapidei" if stone else "legno",
            inps_sector=sector,
            activity=EmployerActivity.STONE_WORKING if stone else None,
        ),
        ccnl_id="legno-lapidei-artigianato-confartigianato",
        level_code="5" if stone else "D",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    )


def _shares(result: PeriodResult) -> tuple[Decimal, Decimal]:
    components = {c.name: c.amount for c in result.contribution_breakdown.components}
    return (
        components.get("solidarity_fund_employer", Decimal(0)),
        components.get("solidarity_fund_employee", Decimal(0)),
    )


def test_fsba_is_of_the_craft_firms_alone() -> None:
    """Art. 1: at wood D 1,639.71 x 0.45% = 7.38 employer, x 0.15% = 2.46 worker."""
    owed = (Decimal("7.38"), Decimal("2.46"))
    assert _shares(_run()) == _shares(_run(TaxSector.ARTIGIANATO)) == owed
    assert _shares(_run(TaxSector.INDUSTRIA)) == (Decimal(0), Decimal(0))


def test_stone_working_cigo_excludes_fsba() -> None:
    """Circ. 76: 3.30% stone operaio CIGO; the FSBA of art. 1 is not on top."""
    assert _shares(_run(stone=True)) == (Decimal(0), Decimal(0))
