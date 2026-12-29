"""Logistica art. 9, the allowances of an uneasy schedule (p. 28).

Read on the page image: "una indennità di disagio pari a 50 euro per ogni
settimana" of a schedule changed under cc. 4, 4 bis and 6, and "8 euro per
ogni giornata di flessibilità inserita nel programma".  Two weeks are 100.00
and three days 24.00, on top of the pay of the hours (cc. 15 and 16).

Two shares of the hourly pay of level 3, 1,946.84 / 168: "una maggiorazione
pari al 10%" for the hours a lunch break is stretched by (c. 8), 11.59 for ten,
and 35% for the "decima ora" of a day (c. 6), 32.45 for eight.

L. 199/2025 art. 1 c. 10 taxes at 15% the "indennità di turno e ulteriori
emolumenti connessi al lavoro a turni": these pay a change of the schedule and
keep the ordinary tax.  Art. 37 c. 2 lists the pay of the TFR and does not
name them.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.events import ShiftKind, ShiftWorkEvent
from tests.knowledge.italian_payroll_engine.period.builders import (
    CONCIA_D2,
    regular_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("logistica-trasporto-confetra")

_WEEK = "settimana_diversa_programmazione"
_DAY = "giornata_flessibilita"
_STAFF = replace(
    CONCIA_D2,
    ccnl_id="logistica-trasporto-confetra",
    level_code="3",
    category=None,
    roles=frozenset(),
)


def _run(
    service: str,
    count: int | None = None,
    stated: Decimal | None = None,
    hours: Decimal | None = None,
) -> PeriodResult:
    event = ShiftWorkEvent(
        date(2026, 6, 10),
        stated,
        hours=hours,
        kind=ShiftKind.DAY,
        shifts=count,
        service=service,
    )
    request = regular_run(employment=_STAFF, events=(event,))
    return PayrollEngine.bundled().calculate_period(request)


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.endswith("evt0")]


def test_the_weeks_of_a_changed_schedule() -> None:
    """Two weeks: 100.00."""
    assert _paid(_run(_WEEK, 2)) == [Decimal("100.00")]


def test_the_days_of_a_flexible_calendar() -> None:
    """Three days: 24.00."""
    assert _paid(_run(_DAY, 3)) == [Decimal("24.00")]


def test_the_stretched_lunch_break() -> None:
    """Ten hours at 10%: 11.59."""
    result = _run("pausa_estesa", hours=Decimal(10))
    assert _paid(result) == [Decimal("11.59")]


def test_the_tenth_hours() -> None:
    """Eight hours at 35%: 32.45."""
    result = _run("decima_ora", hours=Decimal(8))
    assert _paid(result) == [Decimal("32.45")]


def test_the_allowances_take_the_ordinary_tax() -> None:
    """No 15% on them, at the CCNL amount or at a better one of the firm."""
    for result in (
        _run(_WEEK, 2),
        _run(_DAY, 3),
        _run(_WEEK, 2, Decimal(120)),
        _run("pausa_estesa", hours=Decimal(10)),
        _run("decima_ora", hours=Decimal(8)),
    ):
        assert not [e for e in result.ledger_entries if e.account == "substitute_tax"]
