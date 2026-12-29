"""Logistica art. 57 c. 8: the apprentice percentage scales the minimo alone.

Testo unico of 25 September 2025 (sha256 99d743d0...), art. 57 c. 8: the
tabella A fixes for each level "il trattamento retributivo da calcolarsi in
percentuale sul minimo contrattuale"; the tables of pp. 80-82 print the
minimo and the EPA (elemento professionale d'area) in columns of their own.
The bundle scales the minimo and pays the EPA whole (maintainer decision of
2026-12-19, the worker-favourable reading over Confetra circ. 283/2024).

March 2026, tranche of 1 January 2026:

- level 3, minimo 1,916.84, EPA 30.00: 75% = 1,437.63, 85% = 1,629.31,
  100% from month 24;
- viaggiante G1, minimo 1,849.41, EPA 26.67: 75% = 1,387.0575 = 1,387.06,
  85% = 1,572.00.

The EDR of 2021 is not scaled either (``apprenticeship_pct_relevant``).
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
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.inputs import Apprentice

_STAFF = "logistica-trasporto-confetra"
_TRAVEL = "logistica-trasporto-confetra-viaggiante"


def _pay(
    ccnl: str, level: str, track: str, months: int, category: WorkerCategory
) -> dict[str, Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                roles=frozenset(),
                level_code=level,
                contract_type=Apprentice(months_elapsed=months, track=track),
                category=category,
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(regione="IT-25", comune_belfiore="F205"),
        )
    )
    return {
        item.item_id.removesuffix("_2026-03-regular"): item.amount
        for item in result.pay_items
        if item.item_id.startswith(("base_salary_", "allowance_EPA_"))
    }


@pytest.mark.census("logistica-trasporto-confetra")
@pytest.mark.parametrize(
    ("months", "base"),
    [(5, "1437.63"), (15, "1629.31"), (30, "1916.84")],
    ids=["first-year", "second-year", "after-24-months"],
)
def test_the_staff_apprentice_is_paid_the_epa_whole(months: int, base: str) -> None:
    """Level 3: the percentage of the minimo, plus the whole EPA of 30.00."""
    pay = _pay(_STAFF, "3", "standard", months, WorkerCategory.IMPIEGATO)

    assert pay == {"base_salary": Decimal(base), "allowance_EPA": Decimal("30.00")}


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize(
    ("months", "base"),
    [(5, "1387.06"), (15, "1572.00")],
    ids=["first-year", "second-year"],
)
def test_the_driver_apprentice_is_paid_the_epa_whole(months: int, base: str) -> None:
    """Viaggiante G1: the percentage of the minimo, plus the whole EPA of 26.67."""
    pay = _pay(_TRAVEL, "G1", "drivers_g_h", months, WorkerCategory.OPERAIO)

    assert pay == {"base_salary": Decimal(base), "allowance_EPA": Decimal("26.67")}
