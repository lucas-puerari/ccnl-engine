"""Proprietari di fabbricati: the INPS rates of porters, cleaners and clerks.

INPS circ. 194/2014, Allegato 1, Tabella 7.20 (p. 133), CSC 7.06.01, before
the ammortizzatori of today:

- Portieri: Fondo pensioni 32.30, no malattia, total 35.03, worker 8.84.
- Operai e pulitori: 33.00, malattia 2.44, total 38.17, worker 9.19.
- Impiegati: 33.00, no malattia, total 35.73, worker 9.19.

FIS (INPS circ. 76/2022, p. 22, names the CSC): 0.50% up to five employees,
0.80% above, a third of it the worker's.  CCNL 30 October 2025, art. 110 c. 2:
D1 goes with the porters, D2, D3 and D4 with the clerks.

March 2026, hired in January 2020, up to five employees; the INPS minimum of
the month is 1,511:

- A3 1,379.32 and D1: worker 8.84% + 0.16667% = 136.09; employer 26.19% +
  0.33333% = 400.77.
- B4 1,370.02: worker 9.35667% = 141.38; employer 28.98% + 0.33333% = 442.92.
- D3 1,458.58: worker 141.38; employer 26.54% + 0.33333% = 406.06.
- C4 on its own 1,539: 144.00 and 413.58.
- Six employees, A3: worker 8.84% + 0.26667% = 137.60; employer 26.19% +
  0.53333% = 403.79.
- A fixed term adds the 1.40% of the law: 400.77 + 21.15 = 421.92.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import FixedTerm, Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO


@pytest.mark.parametrize(
    ("level", "category", "headcount", "contract", "worker", "employer"),
    [
        ("A3", _OPERAIO, 1, Permanent(), "136.09", "400.77"),
        ("A3", _OPERAIO, 5, Permanent(), "136.09", "400.77"),
        ("A3", _OPERAIO, 6, Permanent(), "137.60", "403.79"),
        ("A3", _OPERAIO, 5, FixedTerm(), "136.09", "421.92"),
        ("D1", _OPERAIO, 5, Permanent(), "136.09", "400.77"),
        ("B4", _OPERAIO, 5, Permanent(), "141.38", "442.92"),
        ("D3", _IMPIEGATO, 5, Permanent(), "141.38", "406.06"),
        ("C4", _IMPIEGATO, 5, Permanent(), "144.00", "413.58"),
    ],
)
def test_each_group_pays_its_column(
    level: str,
    category: WorkerCategory,
    headcount: int,
    contract: Permanent | FixedTerm,
    worker: str,
    employer: str,
) -> None:
    """The month of April 2026, by profile and size of the employer."""
    result = commercio_run(
        month=4,
        ccnl_id="portieri-fabbricati-confedilizia",
        level_code=level,
        category=category,
        contract_type=contract,
        employer=EmployerProfile(headcount=Headcount(headcount)),
    )
    paid = result.contribution_breakdown
    assert (paid.employee, paid.employer) == (Decimal(worker), Decimal(employer))
