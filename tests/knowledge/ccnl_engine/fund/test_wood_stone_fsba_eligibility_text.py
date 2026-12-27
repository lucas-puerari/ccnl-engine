"""FSBA regulation arts. 1 and 3 pp. 1-2; INPS circ. 76/2022 p. 7.

Only an employer attesting the regulation's CSC 4/7B craft membership (or
its express alternative) owes FSBA. Choosing this CCNL or its PMI ladder
alone does not attest membership. Stone-working CIGO is independent.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import PeriodResult
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.inputs import EmploymentPeriod, WorkerCategory
from ccnl_engine.regime.models import EmployerActivity
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")


def _run(*, covered: bool | None, stone: bool = False) -> PeriodResult:
    return commercio_run(
        month=1,
        employer=EmployerProfile(
            headcount=Headcount(15),
            subsector="lapidei" if stone else "legno",
            solidarity_fund_covered=covered,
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


def test_fsba_needs_craft_eligibility_not_merely_the_ccnl() -> None:
    """Art. 1: the fund is owed by CSC 4/7B craft firms, not all PMI.

    At wood D EUR 1639.71, 0.45% = EUR 7.38 employer;
    0.15% = EUR 2.46 worker, rather than charging both to every firm.
    """
    yes, no, unknown = (_run(covered=value) for value in (True, False, None))
    assert _shares(yes) == (Decimal("7.38"), Decimal("2.46"))
    assert _shares(no) == _shares(unknown) == (Decimal(0), Decimal(0))
    assert any(i.fact == "solidarity_fund_covered" and i.blocks for i in unknown.issues)


def test_stone_working_cigo_excludes_fsba_even_when_covered() -> None:
    """Circ. 76: 3.30% stone operaio CIGO; art. 1 FSBA is not extra."""
    result = _run(covered=True, stone=True)
    assert _shares(result) == (Decimal(0), Decimal(0))
    assert not any(i.fact == "solidarity_fund_covered" for i in result.issues)
