"""Comparto Funzioni Locali: what an unpaid day and a strike take off, by hand.

CCNL 16.11.2022 (pages of the PDF), in force for what the later ones leave:

- Art. 74 cc. 3-4 (p. 95): "la corrispondente retribuzione mensile" over 156 an
  hour and over 26 a day.
- Art. 74 c. 2 (pp. 94-95): lett. c) is the individual monthly pay; the indennità
  di comparto is in lett. d) alone.
- Art. 83 c. 1 (p. 103): the hour of a strike is that of lett. c).

An Istruttore has 2,051.69 a month in March 2026: 2,019.63 of tabellare and 32.06
of indennità di comparto.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_DAY = date(2026, 3, 2)


def _run(*events: AbsenceEvent) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="funzioni-locali-aran",
        level_code="ISTRUTTORI",
        category=WorkerCategory.IMPIEGATO,
        month=3,
    )


def _off(hours: str, days: int | None, reason: str | None) -> Decimal:
    """Return what an absence takes off the month.

    Returns:
        The amount of its deduction.
    """
    absence = AbsenceEvent(
        _DAY,
        Decimal(hours),
        end_date=None if days is None else _DAY + timedelta(days=days - 1),
        working_days=days,
        no_pay_due=False,
        suspends_accrual=False,
        reason=reason,
    )
    (item,) = (i for i in _run(absence).pay_items if i.kind == "absence_deduction")
    return item.amount


@pytest.mark.parametrize(
    ("hours", "days", "off"),
    [
        ("7.2", 1, "78.91"),
        ("36", 5, "394.56"),
        ("2", None, "26.30"),
        ("7.2", None, "78.91"),
    ],
    ids=["a-day", "a-week", "two-hours", "a-day-in-hours"],
)
def test_an_unpaid_absence_takes_off_the_whole_pay(
    hours: str, days: int | None, off: str
) -> None:
    """2,051.69 / 26 is 78.91 a day, / 156 is 13.1519 an hour, up to the day."""
    assert gross_before_public_tfr(_run()) == Decimal("2051.69")
    assert _off(hours, days, None) == Decimal(off)


@pytest.mark.parametrize(
    ("hours", "days", "off"),
    [("7.2", 1, "77.68"), ("2", None, "25.89"), ("7", None, "90.62")],
    ids=["a-day", "two-hours", "seven-hours"],
)
def test_a_strike_leaves_the_comparto_allowance(
    hours: str, days: int | None, off: str
) -> None:
    """2,019.63 / 26 is 77.68 a day, / 156 is 12.9464 for each hour of a short one."""
    assert _off(hours, days, "strike") == Decimal(off)
