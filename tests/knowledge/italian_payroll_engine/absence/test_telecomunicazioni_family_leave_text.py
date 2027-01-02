"""Telecomunicazioni: paternity and violence leave at the whole pay.

Coordinated text of the CCNL of 11 November 2025, art. 38 c. 10, PDF p. 100: "Per
i giorni di fruizione del congedo è riconosciuta una indennità pari al 100% della
retribuzione".  Art. 32 c. 19, p. 90: "percepisce una indennità corrispondente
all'ultima retribuzione".

Level C1, ten working days of March 2026: 1,988.73 x 10 / 26 = 764.89 taken off.
INPS pays 1,988.73 x 13 / 12 / 30 = 71.82 a day, 718.15; the employer adds 46.74.
On a pay of the month before of 3,000.00 INPS pays 1,083.33 and nothing is added.

The violence leave "matura integralmente anzianità, ferie, tredicesima mensilità,
Trattamento di Fine Rapporto" (p. 90).  A whole March: 2 days of ferie, a twelfth
of the thirteenth a month, and the TFR on the whole pay, 1,988.73 / 13.5 = 147.31
less 0.5% of the month base of 409.00, 2.05: 145.26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    PaternityLeaveEvent,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_MARCH = [date(2026, 3, d) for d in range(2, 28)]
_WORKED = tuple(d for d in _MARCH if d.isoweekday() < 6)
_BEFORE = InpsSicknessBase(Decimal("1988.73"), Decimal(0))


@pytest.mark.parametrize(
    ("before", "paid"),
    [("1988.73", ["764.89", "718.15", "46.74"]), ("3000", ["764.89", "1083.33"])],
    ids=["topped-up", "inps-pays-more"],
)
def test_ten_days_of_paternity_leave(before: str, paid: list[str]) -> None:
    """The ten days of the law, on two pays of the month before."""
    base = InpsSicknessBase(Decimal(before), Decimal(0))
    event = PaternityLeaveEvent(_WORKED[:10], base)

    assert events_pay(run_tlc(events=(event,))) == paid


def test_twenty_days_for_a_multiple_birth() -> None:
    """Twenty working days: 1,529.79 taken off, 1,436.31 from INPS, 93.48 added."""
    event = PaternityLeaveEvent(_WORKED, _BEFORE, multiple_birth=True)

    assert events_pay(run_tlc(events=(event,))) == ["1529.79", "1436.31", "93.48"]


def test_ten_days_of_violence_leave() -> None:
    """The same day of pay and of INPS."""
    event = GenderViolenceLeaveEvent(_WORKED[:10], violence_base_pay=_BEFORE)

    assert events_pay(run_tlc(events=(event,))) == ["764.89", "718.15", "46.74"]


def test_a_month_of_violence_leave_accrues_like_a_worked_one() -> None:
    """Every working day of March on leave; the thirteenth from January."""
    days = (*_WORKED, date(2026, 3, 30), date(2026, 3, 31))
    event = GenderViolenceLeaveEvent(days, violence_base_pay=_BEFORE)
    result = run_tlc(events=(event,))

    (thirteenth,) = result.closing_state.accrual.extra_month_windows
    accrued = {b.bucket.value: b.accrued_twelfths for b in result.leave_balances}
    assert accrued == {"ferie": 24, "rol": 72, "ex_festivita": 32}
    assert thirteenth.matured == Decimal(3)
    assert cents(result, "tfr") == {"tfr": "145.26"}
