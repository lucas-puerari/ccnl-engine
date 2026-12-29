"""Unimatica: the INPS sector follows the activity of the firm.

INPS manual of 2021: the production of software is CSC 10635, industria (PDF p.
218); the IT consultancy CSC 70708, terziario (p. 219).  The CCNL is applied by
both (art. 49 L. 88/1989: the activity decides).

March 2026, an impiegato of level 5 (2,065.18, INPS base 2,065) and ten employees:

* terziario: 9.45667% is 195.28 for the worker, 29.51333% is 609.45 for the firm;
* industria: 9.19% is 189.77 for the worker, 28.46% is 587.70 for the firm.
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

_CCNL = "informatica-pmi-unimatica"
pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_SINCE_2026 = EmploymentPeriod(date(2026, 1, 1), None)


@pytest.mark.parametrize(
    ("sector", "worker", "firm"),
    [
        (None, "189.77", "587.70"),
        (TaxSector.INDUSTRIA, "189.77", "587.70"),
        (TaxSector.TERZIARIO, "195.28", "609.45"),
    ],
    ids=["not-stated", "industria", "terziario"],
)
def test_the_contributions_by_sector(
    sector: TaxSector | None, worker: str, firm: str
) -> None:
    """The stated sector sets the rates; none reads the industria, with a notice."""
    result = commercio_run(
        ccnl_id=_CCNL,
        level_code="5",
        category=WorkerCategory.IMPIEGATO,
        employment_period=_SINCE_2026,
        employer=EmployerProfile(headcount=Headcount(10), inps_sector=sector),
    )

    assert amounts(result, "inps_employee") == [Decimal(worker)]
    assert amounts(result, "inps_employer") == [Decimal(firm)]
    notices = [i.blocks for i in result.issues if i.code == "inps_sector_unknown"]
    assert notices == ([False] if sector is None else [])
