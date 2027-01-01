"""FIPE art. 184 c. 2: the quattordicesima is paid with the pay of July.

CCNL of 8 February 2018 (sha256
32a2831b6ff1965adf82da1714f46ac6dc46102971012d6f646368837f72cf85, p. 126):
"La quattordicesima mensilità dovrà essere corrisposta con la retribuzione
del mese di luglio", on the pay "in atto al 30 giugno" (c. 1).  The run keeps
June as its competence and is paid on the day of the July payslip, the
plan's own day included.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.extra_month.schedule.rules import extra_payment_date
from tests.unit.italian_payroll_engine.builders import year_plan

_ENGINE = PayrollEngine.bundled()
_FIPE = (
    "pubblici-esercizi-fipe-angem",
    "pubblici-esercizi-fipe-angem-ristorazione-collettiva",
)


@pytest.mark.parametrize("ccnl_id", _FIPE)
def test_the_fourteenth_is_paid_with_the_july_payslip(ccnl_id: str) -> None:
    """The June quattordicesima on the day of the July pay, 28 July."""
    payments = {
        str(p.run_id): p.payment_date
        for p in _ENGINE.plan_payments(year_plan(2026, ccnl_id, "4"))
    }

    assert (
        payments["2026-06-fourteenth"]
        == payments["2026-07-regular"]
        == date(2026, 7, 28)
    )


@pytest.mark.parametrize(
    ("day", "paid"), [(28, date(2026, 7, 28)), (31, date(2026, 7, 31))]
)
def test_the_day_follows_the_payslip_day(day: int, paid: date) -> None:
    """Without a day of its own the clause takes the payslip day of July."""
    ccnl = load_ccnl(_FIPE[0])
    assert extra_payment_date(ccnl, "fourteenth", 2026, 6, day) == paid


def test_a_ccnl_without_the_clause_pays_in_its_month() -> None:
    """Alimentari names no day: the June payslip day."""
    ccnl = load_ccnl("alimentari-federalimentare")
    assert extra_payment_date(ccnl, "fourteenth", 2026, 6, 28) == date(2026, 6, 28)
