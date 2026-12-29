"""A firm INPS classifies apart from the CCNL it applies (art. 49 L. 88/1989).

Acconciatura, level 3, March 2026, ten employees: the pay of 1,472.00 is
below the INPS minimum, so the base is 58.13 x 26 = 1,511.38, to the euro
1,511.00.  A firm of the terziario pays the FIS (0.80% from 6 to 15
employees, a third of it on the worker: D.Lgs. 148/2015 art. 29 c. 8) and
the rates of the terziario in place of the FSBA of the artisan firms
(0.45% + 0.15%):

- worker 9.19% = 138.86, FIS 0.26667% = 4.03, in place of FSBA 2.27;
- employer 23.81% = 359.77 and 1.61 + 0.20 + 2.44 + 0.24 + 0.68 + 0.53333 =
  5.70333% = 86.18, in place of 3.12% = 47.14 and FSBA 6.80.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.inputs import Permanent, TaxSector, WorkerCategory


@pytest.mark.parametrize(
    ("sector", "employee", "employer"),
    [
        (None, Decimal("141.13"), Decimal("413.71")),
        (TaxSector.ARTIGIANATO, Decimal("141.13"), Decimal("413.71")),
        (TaxSector.TERZIARIO, Decimal("142.89"), Decimal("445.95")),
    ],
)
def test_a_hairdresser_outside_the_crafts_pays_the_fis(
    sector: TaxSector | None, employee: Decimal, employer: Decimal
) -> None:
    """The firm that states nothing keeps the FSBA of the artigianato."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="acconciatura-estetica-confartigianato",
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(10), inps_sector=sector),
        )
    )
    breakdown = result.contribution_breakdown
    assert (breakdown.employee, breakdown.employer) == (employee, employer)
    funds = {c.name for c in breakdown.components if "solidarity_fund" in c.name}
    assert bool(funds) is (sector is not TaxSector.TERZIARIO)
