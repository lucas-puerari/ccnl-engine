"""Cooperative sociali: the ratei, the notice and the end in the probation.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.
C1 in 2026, 1,545.21 a month, three scatti of 18.59 from January 2020.

- Art. 32 (p. 67): an end in the prova pays "le giornate e [...] ore di lavoro,
  nonché i ratei di ferie, di 13a e di trattamento di fine rapporto", "senza
  obbligo di preavviso né di relativa indennità".  The 14th of art. 79 bis,
  born in 2025, is not in the list, the same as in the CCNL of 2019; it pays
  the twelfths at every "cessazione": its twelfth is paid (declared).
- Art. 33 (p. 68): "un'indennità pari all'importo della retribuzione del
  periodo di mancato preavviso", 15 days to three years, 30 past them; art. 79
  bis puts the 14th in it.  1,600.98 x 13.5 / 12, 1,545.21 x 13.5 / 12 / 2.
- Art. 42 E (p. 77): a dismissal for a cause "esclude la liquidazione
  dell'indennità sostitutiva del preavviso, fatto salvo il [...] trattamento di
  fine rapporto".
- Art. 60 (p. 97): 1/12 of the ferie a month, "La frazione di mese superiore a
  15 giorni" as a whole one.
- Arts. 79 and 79 bis (p. 110): a month for the 13th, half for the 14th "nel
  mese di corresponsione"; a fraction above "15 giorni lavorativi", on a week of
  six days: from 11 May they are 18, from 14 May 15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun, PeriodResult
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
    tfr_quota,
)

pytestmark = pytest.mark.census("cooperative-sociali")

_CCNL, _END = "cooperative-sociali", date(2026, 3, 20)


def _hired(day: date, *, month: int = 5, run: PayrollRun | None = None) -> PeriodResult:
    return commercio_run(
        month=month,
        run=run,
        ccnl_id=_CCNL,
        level_code="C1",
        employment_period=EmploymentPeriod(day),
    )


def test_an_end_in_the_probation_pays_the_ratei() -> None:
    """2 to 20 March: a twelfth of each, and the TFR of all of them.

    1,352.06 / 13.5 less 0.50% of the INPS base = 93.39.
    """
    result = terminate(
        Leaver(_CCNL, "C1", date(2026, 3, 2)), _END, probation_until=date(2026, 4, 30)
    )

    assert amounts(result, "extra_month_thirteenth") == [Decimal("128.77")]
    assert amounts(result, "extra_month_fourteenth") == [Decimal("64.38")]
    assert amounts(result, "leave_ferie") == [Decimal("128.77")]
    assert tfr_quota(result) == Decimal("93.39")
    assert [i for i in result.pay_items if i.kind == "notice_indemnity_item"] == []


@pytest.mark.parametrize(
    ("hired", "cause", "kind", "amount"),
    [
        (
            date(2020, 1, 1),
            TerminationCause.DISMISSAL,
            "notice_indemnity_item",
            "1801.10",
        ),
        (
            date(2025, 1, 1),
            TerminationCause.DISMISSAL,
            "notice_indemnity_item",
            "869.18",
        ),
        (
            date(2020, 1, 1),
            TerminationCause.RESIGNATION,
            "employee_withholding_item",
            "1801.10",
        ),
    ],
    ids=["dismissal-30-days", "dismissal-15-days", "resignation"],
)
def test_the_notice_not_given_is_paid(
    hired: date, cause: TerminationCause, kind: str, amount: str
) -> None:
    """Owed by the side that ends the employment."""
    result = terminate(Leaver(_CCNL, "C1", hired), _END, cause)
    found = [
        i.amount
        for i in result.pay_items
        if i.kind == kind and ("evt0" in i.item_id or "notice" in i.item_id)
    ]

    assert found == [Decimal(amount)]


def test_a_dismissal_for_a_cause_pays_no_notice() -> None:
    """The ratei and the TFR stay due."""
    result = terminate(Leaver(_CCNL, "C1", date(2020, 1, 1)), _END, just_cause=True)

    assert [i for i in result.pay_items if i.kind == "notice_indemnity_item"] == []
    assert tfr_quota(result) == Decimal("152.05")


@pytest.mark.parametrize(
    ("day", "months", "pay"),
    [
        (date(2025, 1, 1), 12, "1545.21"),
        (date(2026, 5, 11), 8, "1030.14"),
        (date(2026, 5, 14), 7, "901.37"),
    ],
    ids=["whole-year", "18-working-days", "15-working-days"],
)
def test_the_thirteenth_by_twelfths(day: date, months: int, pay: str) -> None:
    """1,545.21 for each month of service of 2026."""
    result = _hired(day, month=12, run=PayrollRun.thirteenth(2026, 12))

    assert result.period_gross == Decimal(pay)
    assert abs(Decimal("1545.21") * months / 12 - Decimal(pay)) < Decimal("0.01")


@pytest.mark.parametrize(
    ("day", "pay"),
    [(date(2025, 7, 1), "772.61"), (date(2026, 3, 2), "257.53")],
    ids=["july-to-june", "four-months"],
)
def test_the_fourteenth_from_july_to_june(day: date, pay: str) -> None:
    """Half a month in June 2026, 772.605, or four twelfths of it."""
    result = _hired(day, month=6, run=PayrollRun.fourteenth(2026, 6))

    assert result.period_gross == Decimal(pay)


@pytest.mark.parametrize(("day", "accrued"), [(16, Decimal(26) / 12), (17, Decimal(0))])
def test_the_ferie_of_the_month_of_the_hiring(day: int, accrued: Decimal) -> None:
    """Sixteen days of May are a whole month, fifteen are none."""
    (ferie,) = (
        b.accrued
        for b in _hired(date(2026, 5, day)).leave_balances
        if b.bucket is LeaveBucket.FERIE
    )

    assert ferie == accrued


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("A1", date(2025, 1, 1), "764.92"),
        ("C2", date(2025, 1, 1), "1789.94"),
        ("D2", date(2025, 1, 1), "2915.71"),
        ("F1", date(2025, 1, 1), "7399.82"),
        ("E2", date(2020, 1, 1), "9359.64"),
    ],
    ids=["A1-15-days", "C2-30-days", "D2-45-days", "F1-90-days", "E2-120-days"],
)
def test_the_notice_of_each_level(level: str, hired: date, amount: str) -> None:
    """The calendar days of the table of art. 33 (p. 68), 13.5 payments a year.

    Monthly pay x 13.5 / 12 x days / 30: A1 1,359.85 for 15 days, C2 1,591.06
    for 30, D2 1,727.83 for 45, F1 2,192.54 for 90; past three years E2,
    1,985.42 + three scatti of 31.50 = 2,079.92, for 120.
    """
    result = terminate(Leaver(_CCNL, level, hired), _END)
    found = [i.amount for i in result.pay_items if i.kind == "notice_indemnity_item"]

    assert found == [Decimal(amount)]
