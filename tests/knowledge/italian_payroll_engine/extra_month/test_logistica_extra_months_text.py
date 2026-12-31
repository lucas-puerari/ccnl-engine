"""The tredicesima and quattordicesima of Logistica, arts. 18 and 19.

Testo unico of 6 December 2024, signed 25 September 2025, pp. 41-42:

- art. 18 c. 1: the tredicesima, "La corresponsione di tale mensilità
  avverrà normalmente il 16 dicembre"; c. 2: "tanti dodicesimi [...] per
  quanti sono i mesi di servizio prestato [...] Le frazioni di mese non
  superiori ai 15 giorni non saranno calcolate mentre saranno considerate
  come mese intero se superiori a 15 giorni";
- art. 19 c. 2: the quattordicesima "entro la prima decade di luglio [...]
  riferita [...] al periodo dall'1 luglio dell'anno precedente al 30 giugno
  dell'anno in corso", with the same twelfths and fractions.

The quattordicesima keeps June as its competence and is paid on 10 July.  A
worker hired on 17 March 2026 has 15 days of March, not counted: nine months
of tredicesima (April to December) and three of quattordicesima (April to
June).  Hired on 16 March, the 16 days count: ten and four.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.qualification.services import month_accrual_rule
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from tests.unit.italian_payroll_engine.builders import year_plan

_ENGINE = PayrollEngine.bundled()


def _months(ccnl: str, kind: ExtraMonthKind, hired: date) -> int:
    paid, start = (12, 1) if kind is ExtraMonthKind.THIRTEENTH else (6, 7)
    schedule = ExtraMonthSchedule(
        kind=kind, name=kind.value, payment_month=paid, accrual_window_start_month=start
    )
    rule = month_accrual_rule(load_ccnl(ccnl))
    period = EmploymentPeriod(hired, None)
    return ExtraMonthAccrual.of(schedule, 2026, period, rule=rule).months


@pytest.mark.parametrize(
    "ccnl",
    ["logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante"],
    ids=["logistica-trasporto-confetra", "logistica-trasporto-confetra-viaggiante"],
)
def test_the_payment_days(ccnl: str) -> None:
    """The tredicesima on 16 December, the June quattordicesima on 10 July."""
    level = "3" if ccnl == "logistica-trasporto-confetra" else "C3"
    payments = {
        str(p.run_id): p.payment_date
        for p in _ENGINE.plan_payments(year_plan(2026, ccnl, level))
    }

    assert payments["2026-12-thirteenth"] == date(2026, 12, 16)
    assert payments["2026-06-fourteenth"] == date(2026, 7, 10)


@pytest.mark.parametrize(
    ("ccnl", "hired", "thirteenth", "fourteenth"),
    [
        ("logistica-trasporto-confetra", date(2026, 3, 17), 9, 3),
        ("logistica-trasporto-confetra", date(2026, 3, 16), 10, 4),
        ("logistica-trasporto-confetra-viaggiante", date(2026, 3, 17), 9, 3),
        ("logistica-trasporto-confetra-viaggiante", date(2026, 3, 16), 10, 4),
    ],
    ids=[
        "logistica-trasporto-confetra-fifteen-days",
        "logistica-trasporto-confetra-sixteen-days",
        "logistica-trasporto-confetra-viaggiante-fifteen-days",
        "logistica-trasporto-confetra-viaggiante-sixteen-days",
    ],
)
def test_the_twelfths_count_a_month_over_fifteen_days(
    ccnl: str, hired: date, thirteenth: int, fourteenth: int
) -> None:
    """Art. 18 c. 2 and art. 19 c. 2: over 15 days is a whole month."""
    assert _months(ccnl, ExtraMonthKind.THIRTEENTH, hired) == thirteenth
    assert _months(ccnl, ExtraMonthKind.FOURTEENTH, hired) == fourteenth
