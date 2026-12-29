"""Commercio: an unpaid aspettativa, and a congedo taken from the permits.

2026 text.  The unpaid aspettative: art. 170 c. 3, the elected worker "in
aspettativa non retribuita, per tutta la durata del loro mandato"; art. 172,
the leave for serious family reasons, "non ha diritto alla retribuzione";
art. 176, the training leave, "non ha diritto alla retribuzione"; art. 179,
the leave of a worker in rehabilitation; art. 205, "aspettativa non
retribuita di 30 giorni" for an international adoption.  The caller states
each as an ``AbsenceEvent`` with ``no_pay_due`` and ``suspends_accrual``:
its working days are deducted at the daily quota of art. 214 (one 26th),
and a month left with fewer than 15 days of service accrues no twelfth of
the 13th (art. 224) or the 14th (art. 225): "tanti dodicesimi [...] quanti
sono i mesi interi di servizio prestato", a month whole from 15 days (art.
208).

Art. 169: "congedi retribuiti con facoltà di dedurli dai permessi
individuali di cui all'art. 161", a ``LeaveTakenEvent`` on the ROL that
deducts nothing from the pay.

Level 4 hired on 1 January 2026: 1,783.75 a month in January (base
1,257.46, contingenza 524.22, third element 2.07); a day 68.61.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from functools import cache

import pytest

from italian_payroll_engine import CompetenceYearResult, PayrollEngine, PeriodResult
from italian_payroll_engine.events import AbsenceEvent, LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.run.models import RunKind
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("commercio-confcommercio")

_MONTH = Decimal("1783.75")
_ENGINE = PayrollEngine.bundled()
#: Arts. 172 and 176 from Sunday 1 to Tuesday 17 March: 14 working days,
#: and 14 days of service left in the month (18-31).
_MARCH = AbsenceEvent(
    date(2026, 3, 1),
    Decimal(8 * 14),
    end_date=date(2026, 3, 17),
    working_days=14,
    no_pay_due=True,
    suspends_accrual=True,
)


def _deductions(result: PeriodResult) -> Decimal:
    return -sum(
        (d.amount or Decimal(0) for d in result.decisions if d.capability == "absence"),
        Decimal(0),
    )


@cache
def _year(*, leave: bool) -> CompetenceYearResult:
    periods = {3: replace(RESIDENT_ALGHERO, events=(_MARCH,))} if leave else None
    return _ENGINE.calculate_competence_year(year(commercio_l4(), periods=periods))


def _extra_month(kind: RunKind, *, leave: bool) -> Decimal:
    (result,) = (
        r
        for r in _year(leave=leave).period_results
        if r.run is not None and r.run.run_kind is kind
    )
    return result.period_gross


def test_an_unpaid_aspettativa_deducts_its_working_days() -> None:
    """Five working days from Monday 12 January: 5 x 1,783.75 / 26."""
    event = AbsenceEvent(
        date(2026, 1, 12),
        Decimal(40),
        end_date=date(2026, 1, 16),
        working_days=5,
        no_pay_due=True,
        suspends_accrual=True,
    )
    assert _deductions(regular_period(events=(event,))) == Decimal("343.03")


@pytest.mark.parametrize(
    ("kind", "whole", "less_one_twelfth"),
    [
        # 12/12 and 11/12 of 1,292.46 + 524.22 + 2.07 (base raised in 2026)
        (RunKind.THIRTEENTH, "1818.75", "1667.20"),
        # 6/12 and 5/12 of the same, from January to June
        (RunKind.FOURTEENTH, "891.88", "743.23"),
    ],
)
def test_an_aspettativa_over_half_a_month_takes_its_rateo(
    kind: RunKind, whole: str, less_one_twelfth: str
) -> None:
    """March keeps 14 days of service, under the 15 that count a month."""
    assert _extra_month(kind, leave=False) == Decimal(whole)
    assert _extra_month(kind, leave=True) == Decimal(less_one_twelfth)


def test_a_congedo_taken_from_the_permits_deducts_nothing() -> None:
    """Art. 169: eight hours of the ROL of art. 161, the month in full."""
    event = LeaveTakenEvent(date(2026, 1, 12), LeaveBucket.ROL, Decimal(8))
    result = regular_period(events=(event,))
    assert result.period_gross == _MONTH
    assert _deductions(result) == 0
