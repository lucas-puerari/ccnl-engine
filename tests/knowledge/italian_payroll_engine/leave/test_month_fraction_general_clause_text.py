"""The month served in part, by the general clause of nine agreements.

Terziario Confesercenti art. 204 (PDF p. 152), DMO art. 187 (p. 56), CED art.
161 (p. 104), Agenti immobiliari FIAIP art. 152 (p. 93), Ortofrutticoli art.
79 (p. 44) and Studi art. 130 (p. 68): "le frazioni di anno saranno computate,
a tutti gli effetti contrattuali, per dodicesimi, computandosi come mese intero
le frazioni di mese superiori o uguali a 15 giorni."  Distribuzione cooperativa
art. 181 (p. 195) and Farmacie private art. 51 (p. 23): "superiori a 15 giorni".

It counts the twelfths of the ferie and of the permits, whose clause leaves out
"i periodi in cui non è dovuta, a carico del datore di lavoro, retribuzione".

One twelfth, paid at the end of an employment begun in 2018, on the pay of an
impiegato of March 2026 with his increments (ferie, ROL, ex festività):

- Confesercenti IV, 1,823.00: 2.1667 x / 26 = 151.92; 6 h / 168 = 65.11;
  2.6667 h = 28.94.  DMO IV has the same pay and hours.
- CED 4, 1,852.26: 154.36; 6 h / 173 = 64.24; 28.55.
- FIAIP IV, 1,829.16: 152.43; 4.6667 h / 168 = 50.81; 29.03.
- Ortofrutticoli 4, 1,780.63: 148.39; 5.5 h / 173 = 56.61, no ex festività.
- Studi 4, 1,635.42: 22 / 12 = 1.8333 days, 115.32; 3.3333 h / 170 = 32.07; a
  third of a day (art. 98) / 26 = 20.97.
- Distribuzione cooperativa 4, 1,803.88: 150.32; 6 h / 168 = 64.42; 28.63 (a
  hire after 22 December 2011 works 40 hours, art. 113 c. 5).
- Farmacie private 2, 1,840.84: 153.40; 3.3333 h / 173 = 35.47; 28.38.
- Farmacie rurali 2, 1,792.20: 149.35; 34.53; 27.63.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

#: Level, first day that makes the month, and the pay of ferie, ROL, ex festività.
_MONTHS: dict[str, tuple[str, int, tuple[str, ...]]] = {
    "terziario-confesercenti": ("IV", 15, ("151.92", "65.11", "28.94")),
    "dmo-federdistribuzione": ("IV", 15, ("151.92", "65.11", "28.94")),
    "ced-assoced": ("4", 15, ("154.36", "64.24", "28.55")),
    "agenti-immobiliari-fiaip": ("IV", 15, ("152.43", "50.81", "29.03")),
    "ortofrutticoli-agrumari": ("4", 15, ("148.39", "56.61")),
    "studi-professionali-confprofessioni": ("4", 15, ("115.32", "32.07", "20.97")),
    "distribuzione-cooperativa-ancc": ("4", 16, ("150.32", "64.42", "28.63")),
    "farmacie-private-h121": ("2", 16, ("153.40", "35.47", "28.38")),
    "farmacie-rurali-sussidiate-h121": ("2", 16, ("149.35", "34.53", "27.63")),
}
_AGREEMENTS = [pytest.param(s, marks=pytest.mark.census(s), id=s) for s in _MONTHS]


def _paid(ccnl_id: str, day: int) -> dict[str, Decimal]:
    """Return the leave paid to a worker who leaves on ``day`` March 2026.

    Returns:
        The amount of each bucket.
    """
    period = EmploymentPeriod(
        date(2018, 1, 1), date(2026, 3, day), ended_by=TerminationCause.RESIGNATION
    )
    level = _MONTHS[ccnl_id][0]
    result = march_run(ccnl_id, level, WorkerCategory.IMPIEGATO, period=period)
    return {
        i.item_id.removeprefix("leave_").split("_2026")[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


@pytest.mark.parametrize("ccnl_id", _AGREEMENTS)
def test_the_month_counts_from_the_day_the_clause_names(ccnl_id: str) -> None:
    """The day before pays no twelfth, the day itself pays all of them."""
    _, day, amounts = _MONTHS[ccnl_id]
    buckets = ("ferie", "rol", "ex_festivita")
    assert _paid(ccnl_id, day - 1) == {}
    assert _paid(ccnl_id, day) == {
        b: Decimal(a) for b, a in zip(buckets, amounts, strict=False)
    }


@pytest.mark.parametrize("ccnl_id", _AGREEMENTS)
def test_an_unpaid_absence_takes_its_own_days_only(ccnl_id: str) -> None:
    """Two days without pay keep the month, seventeen (14 left) lose it."""

    def accrued(last: int, working: int) -> set[bool]:
        absence = AbsenceEvent(
            date(2026, 3, 2),
            Decimal(8 * working),
            end_date=date(2026, 3, last),
            working_days=working,
            hourly_rate=Decimal(10),
            no_pay_due=True,
            suspends_accrual=True,
        )
        level = _MONTHS[ccnl_id][0]
        result = march_run(ccnl_id, level, WorkerCategory.IMPIEGATO, absence)
        return {Decimal(b.accrued) > 0 for b in result.leave_balances}

    assert accrued(3, 2) == {True}
    assert accrued(18, 13) == {False}
