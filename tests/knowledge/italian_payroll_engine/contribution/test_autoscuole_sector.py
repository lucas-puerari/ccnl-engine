"""Autoscuole: the INPS sector of the school and the FSBA of the artisan ones.

INPS manual of 2021 (PDF p. 260): CSC 70706, terziario, or 41601, artigianato.
Regolamento FSBA of 2024: art. 1 binds every artisan firm with a worker, art. 3
sets 0.45% and 0.15% up to 15 workers, 0.75% and 0.25% above.

March 2026, an impiegato of level 4: 1057.07 + 442.41 + 10.33 = 1509.81, under
the INPS minimum of 26 days at 58.13, 1511.38; the base is 1511.

* terziario, 4 employees: 9.35667% is 141.38, 29.31333% is 442.92;
* artigianato, 4 employees: 9.19% + 0.15% is 141.13, 24.71% + 0.45% is 380.17,
  the FSBA 2.27 and 6.80;
* artigianato, 20 employees: 9.44% is 142.64, 25.46% is 384.70, the FSBA 3.78
  and 11.33.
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

_CCNL = "autoscuole-unasca"
pytestmark = pytest.mark.census("autoscuole-unasca")

_SINCE_2026 = EmploymentPeriod(date(2026, 1, 1), None)


@pytest.mark.parametrize(
    ("sector", "headcount", "worker", "firm", "fsba"),
    [
        (None, 4, "141.38", "442.92", []),
        (TaxSector.TERZIARIO, 4, "141.38", "442.92", []),
        (TaxSector.ARTIGIANATO, 4, "141.13", "380.17", ["2.27", "6.80"]),
        (TaxSector.ARTIGIANATO, 20, "142.64", "384.70", ["3.78", "11.33"]),
    ],
    ids=["not-stated", "terziario", "artisan", "artisan-above-15"],
)
def test_the_contributions_by_sector(
    sector: TaxSector | None, headcount: int, worker: str, firm: str, fsba: list[str]
) -> None:
    """The stated sector sets the rates; the FSBA is of the artisan schools alone."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="4",
        category=WorkerCategory.IMPIEGATO,
        employment_period=_SINCE_2026,
        employer=EmployerProfile(headcount=Headcount(headcount), inps_sector=sector),
    )
    components = result.contribution_breakdown.components
    fund = [c.amount for c in components if c.name.startswith("solidarity_fund")]

    assert amounts(result, "inps_employee") == [Decimal(worker)]
    assert amounts(result, "inps_employer") == [Decimal(firm)]
    assert fund == [Decimal(a) for a in fsba]
    notices = [i.blocks for i in result.issues if i.code == "inps_sector_unknown"]
    assert notices == ([False] if sector is None else [])
