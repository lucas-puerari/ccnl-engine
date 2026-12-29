"""Unionchimica art. 63 (PDF p. 266): the closed list of the TFR pay.

"La retribuzione annua [...] è quella composta esclusivamente dai seguenti
elementi: minimo contrattuale; scatti di anzianità; 'elemento aggiuntivo ad
personam' di cui all'art. 22; altri elementi retributivi aziendalmente definiti a
livello collettivo; elementi suindicati corrisposti a titolo di tredicesima
[...]; aumenti di merito".

Not in the list: the indennità di funzione of the quadri (160.00, level H),
overtime, the ferie paid at the end and the amount without a company premium of
art. 32 (H 229.00 a year, 19.08; D 155.00, 12.92).  The worker's 0.5% is on the
whole pay, in euro: 3,168.51 + 160.00 + 19.08 = 3,347.59 is 3,348, 16.74, and on
the tredicesima, without the 19.08, 3,329, 16.65; 2,422.42 is 2,422, 12.11.

- Level H, 3,168.51 / 13.5 = 234.70: less 16.74 = 217.96, on the tredicesima less
  16.65 = 218.05.
- Level D, 2,267.00, ten hours of overtime at 10%, 142.50: 2,267.00 / 13.5 =
  167.93, less 12.11 = 155.82.
- The same month with 40 hours of night turn, five nights: 40 x 12.9543 x 0.34 + 5 x 6
  = 206.18, of which the 30.00 "non ha riflesso alcuno su altri istituti [...] ivi
  compreso [...] la sua esclusione dal trattamento di fine rapporto" (art. 17, p.
  140).  2,486.10 is 2,486, 12.43: 167.93 less 12.43 = 155.50.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.events import OvertimeEvent, ShiftKind, ShiftWorkEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, ccnl="chimica-affini-pmi-unionchimica", hired=date(2025, 1, 1))


@pytest.mark.parametrize(
    ("thirteenth", "tfr"),
    [(False, "217.96"), (True, "218.05")],
    ids=["month", "tredicesima"],
)
def test_the_function_allowance_is_out(*, thirteenth: bool, tfr: str) -> None:
    """The quadro is paid the 160.00, the TFR does not count it."""
    month = run(12, level="H", category=WorkerCategory.QUADRO, thirteenth=thirteenth)
    suffix = "thirteenth" if thirteenth else "regular"

    assert paid(month, f"allowance_IND_FUN_2026-12-{suffix}") == Decimal("160.00")
    assert paid(month, f"tfr_2026-12-{suffix}") == Decimal(tfr)


def test_overtime_is_out() -> None:
    """The hours of overtime are paid and leave the TFR base as it was."""
    overtime = OvertimeEvent(date(2026, 9, 8), Decimal(10), non_occasional=True)
    month = run(9, overtime, level="D")

    assert paid(month, "_evt0") == Decimal("142.50")
    assert paid(month, "tfr_2026-09-regular") == Decimal("155.82")


def test_the_night_turn_is_out() -> None:
    """The 34% and the 6.00 a night are paid, the TFR is that of the month."""
    nights = ShiftWorkEvent(
        date(2026, 9, 8), hours=Decimal(40), kind=ShiftKind.NIGHT, shifts=5
    )
    month = run(9, nights, level="D", roles=frozenset())

    assert paid(month, "_evt0") == Decimal("206.18")
    assert paid(month, "tfr_2026-09-regular") == Decimal("155.50")
