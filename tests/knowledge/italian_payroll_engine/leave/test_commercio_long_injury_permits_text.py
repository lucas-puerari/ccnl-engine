"""Commercio art. 193 (testo unico 2026, PDF p. 211), the permits of a long injury.

"Per il periodo successivo al 180° giorno resta esclusa la maturazione della
retribuzione e di tutti gli istituti contrattuali e di legge."  The permits of
art. 161 are of the contract and stop with the 13th and the 14th; the ferie of
the law and the TFR go on (maintainer criterion of 2026-12-06).

Level 4, twenty employees, injured on 1 January 2026: day 180 is 29 June.  June
has twenty-nine days before the 181st and matures 72 / 12 = 6 hours and 32 / 12 =
2.6667; July matures none.  Injured on 16 January day 180 is 14 July, fourteen
days of the month: none; on 17 January 15 July: the month (art. 208).

Left on 31 July, 1,823.00 / 168 = 10.8512 an hour: 65.11 and 28.94 EUR for the
month of a worker not injured, nothing after day 180;
the ferie of the month stay.  The operatori di vendita have an injury article of
their own (protocol, art. 12), without the sentence: their permits go on.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    accrued,
    month,
    paid,
)

pytestmark = pytest.mark.census("commercio-confcommercio")

_CCNL = "commercio-confcommercio"
_FERIE = Decimal("2.1667")
#: In service long enough for the whole hours of ROL.
_HIRED = date(2020, 1, 1)


@pytest.mark.parametrize(
    ("injured", "of", "rol", "festivity"),
    [
        (date(2026, 1, 1), 6, "6.0000", "2.6667"),
        (date(2026, 1, 1), 7, "0.0000", "0.0000"),
        (date(2026, 1, 16), 7, "0.0000", "0.0000"),
        (date(2026, 1, 17), 7, "6.0000", "2.6667"),
    ],
    ids=["june", "july", "fourteen-days", "fifteen-days"],
)
def test_the_permits_stop_after_day_180(
    injured: date, of: int, rol: str, festivity: str
) -> None:
    """The month needs fifteen days up to the 180th; the ferie go on."""
    injury = WorkInjuryEvent(injured, date(2026, 12, 31))
    result = accrued(month(_CCNL, "4", injury, of=of, hired=_HIRED))

    assert result == {
        "ferie": _FERIE,
        "rol": Decimal(rol),
        "ex_festivita": Decimal(festivity),
    }


def test_no_permit_is_left_to_pay() -> None:
    """Who leaves on 31 July has the ferie of the month and no permit."""
    injury = WorkInjuryEvent(date(2026, 1, 1), date(2026, 12, 31))
    ended = date(2026, 7, 31)
    healthy = paid(month(_CCNL, "4", of=7, hired=_HIRED, ended=ended))
    injured = paid(month(_CCNL, "4", injury, of=7, hired=_HIRED, ended=ended))

    assert (healthy["rol"], healthy["ex_festivita"]) == (
        Decimal("65.11"),
        Decimal("28.94"),
    )
    assert injured["ferie"] == healthy["ferie"]
    assert {"rol", "ex_festivita"}.isdisjoint(injured)


def test_the_operatori_di_vendita_keep_theirs() -> None:
    """The injury article of their protocol has no 180th day."""
    injury = WorkInjuryEvent(date(2026, 1, 1), date(2026, 12, 31))

    assert accrued(month(_CCNL, "OV1", injury, of=7)) == accrued(
        month(_CCNL, "OV1", of=7)
    )
