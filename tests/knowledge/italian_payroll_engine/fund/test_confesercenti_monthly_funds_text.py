"""Confesercenti arts. 24, 57, 106, 108 and 111 (text of 2026, pp. 33, 52, 69-73).

- Art. 106: ASTER, "10 euro mensili" of the employer and, "dal 1° aprile 2025",
  3 more; 1 and 1 euro of the worker.  An apprentice is enrolled (art. 57).
- Art. 108: the quadri, a year "euro 350,00 a carico del datore di lavoro e di
  euro 56,00 a carico del lavoratore", 20 more of the employer in 2025 and in
  2026: 390, a twelfth 32.50, and 56 / 12 = 4.67.
- Art. 111: QUADRIFOR, "euro 75,00 [...] di cui euro 50,00 a carico azienda e
  euro 25,00 a carico del lavoratore" a year: 4.17 and 2.08 a month.
- Art. 24: the bilateral body, 0.10% of the employer and 0.05% of the worker on
  paga base and contingenza: 1,781.68 gives 1.78 and 0.89.

The solidarity contribution is 10% of the employer's share of a health fund:
1.30 and 3.25.

FAQ of ASTER: "Nei periodi di aspettativa non retribuita [...] il Regolamento
dell'Ente prevede che in tali periodi [...] il pagamento del contributo viene
sospeso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.fund.health.suspension.rules import SUSPENDED
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod, Permanent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("terziario-confesercenti")


@pytest.mark.parametrize(
    ("level", "contract", "fund", "posted"),
    [
        ("IV", Permanent(), "aster", ["13.00", "1.30", "2.00"]),
        (
            "IV",
            Apprentice(months_elapsed=14, track="standard"),
            "aster",
            ["13.00", "1.30", "2.00"],
        ),
        ("Q", Permanent(), "quas", ["32.50", "3.25", "4.67"]),
        ("Q", Permanent(), "quadrifor", ["4.17", "2.08"]),
        ("Q", Permanent(), "aster", []),
        ("IV", Permanent(), "ebt", ["1.78", "0.89"]),
    ],
    ids=[
        "aster",
        "aster-apprentice",
        "quadri",
        "quadrifor",
        "no-aster-for-quadri",
        "ebt",
    ],
)
def test_the_month_of_each_fund(
    level: str, contract: Permanent | Apprentice, fund: str, posted: list[str]
) -> None:
    """The employer's share, its solidarity contribution, the worker's share."""
    result = commercio_run(
        ccnl_id="terziario-confesercenti",
        level_code=level,
        contract_type=contract,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20),
            contractual_funds=frozenset({"ebt", "aster", "quas", "quadrifor"}),
        ),
    )

    assert amounts(result, fund) == [Decimal(a) for a in posted]


def test_an_unpaid_leave_suspends_aster() -> None:
    """The whole of March in an unpaid leave: no share, no solidarity."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 3, 1),
            Decimal(176),
            end_date=date(2026, 3, 31),
            working_days=26,
            suspends_accrual=True,
            no_pay_due=True,
        ),
        ccnl_id="terziario-confesercenti",
        level_code="IV",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        employer=EmployerProfile(
            headcount=Headcount(20), contractual_funds=frozenset({"ebt", "aster"})
        ),
    )

    assert amounts(result, "aster") == []
    assert SUSPENDED in {i.code for i in result.issues}
