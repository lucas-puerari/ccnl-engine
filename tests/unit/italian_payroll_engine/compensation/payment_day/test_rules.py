"""The day the pay of a quattordicesima is read on."""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine import (
    PayrollRun,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.payment_day.rules import with_pay_day
from italian_payroll_engine.employment.context.models import TemporalContext

_GUARDS = "vigilanza-privata-federdat-gpg"
_PAID = date(2026, 7, 15)


def _read(ccnl_id: str, run: PayrollRun | None, paid: date) -> date | None:
    tctx = TemporalContext.from_period(2026, 6, paid)
    moved = with_pay_day(tctx, load_ccnl(ccnl_id), run)
    assert moved.competence == date(2026, 6, 1)
    assert moved.pay == (moved.pay_from or moved.competence)
    return moved.pay_from


@pytest.mark.parametrize(
    ("ccnl_id", "run", "paid", "day"),
    [
        (_GUARDS, PayrollRun.fourteenth(2026, 6), _PAID, date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 7, 1), date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 9, 1), date(2026, 7, 1)),
        (_GUARDS, PayrollRun.fourteenth(2026, 6), date(2026, 6, 30), None),
        (_GUARDS, PayrollRun.regular(2026, 6), _PAID, None),
        (_GUARDS, None, _PAID, None),
        ("commercio-confcommercio", PayrollRun.fourteenth(2026, 6), _PAID, None),
        ("alimentari-pmi-unionalimentari", PayrollRun.fourteenth(2026, 6), _PAID, None),
    ],
    ids=[
        "july",
        "first-of-july",
        "late",
        "paid-in-june",
        "regular",
        "no-run",
        "pay-of-30-june",
        "no-clause",
    ],
)
def test_the_day_of_the_pay(
    ccnl_id: str, run: PayrollRun | None, paid: date, day: date | None
) -> None:
    """The first of July for a 14th paid from then on, by a clause without a day."""
    assert _read(ccnl_id, run, paid) == day
