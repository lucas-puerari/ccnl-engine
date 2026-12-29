"""Area comunicazione: the INPS sector and the FSBA of the employer.

The CCNL has a part for the "Imprese Artigiane" and one for the "Piccole e Medie
Imprese" (p. 1): the second pay the rates of their own INPS sector.  Art. 17 (p.
15): the FSBA, 0.45% and 0.15%, for the artisan firms.

March 2026, an operaio of level 4 and ten employees: 1,809 euro on the artisan
table, 1,821 on the PMI one.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, TaxSector, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_CCNL = "comunicazione-artigianato-confartigianato"
pytestmark = pytest.mark.census("comunicazione-artigianato-confartigianato")

_SINCE_2025 = EmploymentPeriod(date(2025, 1, 1), None)
_S = TaxSector


@pytest.mark.parametrize(
    ("sector", "subsector", "worker", "firm"),
    [
        (None, None, "168.96", "495.30"),
        (_S.ARTIGIANATO, None, "168.96", "495.30"),
        (_S.INDUSTRIA, "pmi", "167.35", "558.68"),
        (_S.TERZIARIO, "pmi", "172.21", "537.43"),
    ],
    ids=["not-stated", "artigianato", "industria", "terziario"],
)
def test_the_contributions_by_sector(
    sector: TaxSector | None, subsector: str | None, worker: str, firm: str
) -> None:
    """9.19% and 26.93% with the FSBA apart; 9.19% and 30.68% in the industria."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=_SINCE_2025,
        employer=EmployerProfile(
            headcount=Headcount(10), inps_sector=sector, subsector=subsector
        ),
    )

    assert amounts(result, "inps_employee") == [Decimal(worker)]
    assert amounts(result, "inps_employer") == [Decimal(firm)]
    asked = {i.code for i in result.issues if i.blocks} & {"inps_sector_unknown"}
    assert asked == ({"inps_sector_unknown"} if sector is None else set())
