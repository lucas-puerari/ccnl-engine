"""Commercio Confcommercio, annex 3 on the apprenticeship: operatori di vendita.

Protocol of 25 February 2013 (2026 text, PDF pp. 445-446).  Point 3:
"apprendistato finalizzato alla 1a categoria: 1 livello inferiore per i primi
18 mesi; livello di inquadramento corrispondente alla qualifica finale per 18
mesi; apprendistato finalizzato alla 2a categoria: livello di inquadramento
corrispondente alla qualifica finale per l'intero periodo".  Point 5: 36
months.  Point 2: "lo stesso trattamento normativo previsto [...] dal
Protocollo aggiuntivo degli Operatori di Vendita".

March 2026, the second category 994.96 + 526.11 = 1,521.07, the first
1,187.00 + 530.04 = 1,717.04.

Point 2 in an illness of a working week, Monday 2 to Friday 6 March: the
employer pays the operatore the whole pay from the first day (art. 12 of the
protocol, PDF p. 498), so the five days cost the apprentice nothing: 5 x
1,717.04 / 26 = 330.20 taken off and 330.20 paid back, where art. 55 would pay
60% of three days.  The permits are the 9 days of art. 6, 72 hours, 6 a month
from the first one, where art. 53 gives an apprentice none before half the
training.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

_CENT = Decimal("0.01")


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(
    ("level", "months", "hired", "pay"),
    [
        ("OV1", 17, date(2024, 10, 1), "1521.07"),
        ("OV1", 18, date(2024, 9, 1), "1717.04"),
        ("OV2", 17, date(2024, 10, 1), "1521.07"),
        ("OV2", 18, date(2024, 9, 1), "1521.07"),
    ],
    ids=["OV1-17", "OV1-18", "OV2-17", "OV2-18"],
)
def test_the_levels_of_point_3(level: str, months: int, hired: date, pay: str) -> None:
    """The second category for 18 months, then the first; OV2 throughout."""
    result = commercio_run(
        level_code=level,
        contract_type=Apprentice(months),
        employment_period=EmploymentPeriod(hired, None),
    )

    (base,), (contingenza,) = (
        amounts(result, "base_salary"),
        amounts(result, "allowance_CONTINGENZA"),
    )
    assert base + contingenza == Decimal(pay)


@pytest.mark.census("commercio-confcommercio")
def test_the_protocol_holds_in_the_illness_and_for_the_permits() -> None:
    """The whole pay from the first day, and 6 hours of permits a month."""
    result = commercio_run(
        SicknessEpisode("w", date(2026, 3, 2), date(2026, 3, 6)),
        level_code="OV1",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Apprentice(20),
        employment_period=EmploymentPeriod(date(2024, 7, 1), None),
    )
    (deduction, *paid) = [i.amount for i in result.pay_items if "_evt0_" in i.item_id]
    rol = next(b for b in result.leave_balances if b.bucket.value == "rol")

    assert deduction == sum(paid, Decimal(0)) == Decimal("330.20")
    assert Decimal(rol.accrued).quantize(_CENT) == 6
