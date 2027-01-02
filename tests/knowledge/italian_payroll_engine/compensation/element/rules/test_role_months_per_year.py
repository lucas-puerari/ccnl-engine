"""The payments a year of an allowance for a worker holding a role.

Alimentaristi cooperative, protocollo V.P. art. 5 (TU 2019-2023, PDF p. 63,
sha256 a38eb5c832d99cddb4c6fe1b31c24b72291c8362b8633aa3c523c6a189fc043a):
"La 14ma mensilità del viaggiatore o piazzista sarà computata sul minimo
tabellare, l'indennità di contingenza e sugli aumenti biennali di
anzianità": the IAR of a V.P. is paid 13 times, out of the fourteenth.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.integration.italian_payroll_engine.default.builders import _january
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

_VP = frozenset({"viaggiatore_piazzista"})


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_fourteenth_run_of_a_vp_leaves_the_iar_out() -> None:
    """The June fourteenth of a V.P. pays the IAR item of no other worker."""
    base = _january()

    def items(roles: frozenset[str]) -> list[str]:
        employment = replace(
            base.employment,
            ccnl_id="alimentaristi-cooperative-e016",
            level_code="2",
            category=None,
            roles=roles,
            employment_period=EmploymentPeriod(date(2024, 1, 1)),
            seniority=new_hire(),
        )
        result = PayrollEngine().calculate_period(
            replace(
                base,
                employment=employment,
                run=PayrollRun.fourteenth(2026, 6),
                payment_date=date(2026, 6, 28),
            )
        )
        return [str(i.amount) for i in result.pay_items if i.kind.endswith("earning")]

    other, vp = items(frozenset()), items(_VP)
    assert len(other) == len(vp) + 1
    assert set(vp) < set(other)


@pytest.mark.census("alimentari-federalimentare")
@pytest.mark.parametrize("role", ["sales_representative", "travelling_salesperson"])
@pytest.mark.parametrize(
    ("level", "amount"), [("2", "2518.31"), ("3", "2088.48")], ids=["cat-1", "cat-2"]
)
def test_the_fourteenth_of_a_food_industry_salesman(
    role: str, level: str, amount: str
) -> None:
    """Food industry, protocollo VV.PP. art. 5 (CCNL 1 March 2024, p. 167).

    Minimo and contingenza, no step matured: I category (level 2) 1987.80 +
    530.51 = 2518.31, II (level 3) 1566.16 + 522.32 = 2088.48.  The EDR has 13
    payments and the IAR is not listed.
    """
    result = commercio_run(
        run=PayrollRun.fourteenth(2026, 6),
        payment_date=date(2026, 6, 28),
        ccnl_id="alimentari-federalimentare",
        level_code=level,
        category=WorkerCategory.IMPIEGATO,
        roles=frozenset({role}),
        employment_period=EmploymentPeriod(date(2025, 7, 1)),
    )
    assert result.period_gross == Decimal(amount)
