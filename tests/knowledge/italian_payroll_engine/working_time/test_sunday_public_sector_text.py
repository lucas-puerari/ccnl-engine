"""Overtime of the public sector on a Sunday of who rests on another day.

Ten hours on Sunday 8 November 2026, by day and at night, the weekly rest on
Tuesday: the festive rate, not that of a weekday.
- Funzioni locali art. 32 c. 5 (PDF p. 43), art. 30 c. 5 (PDF p. 42): 30%, at
  night 50%.  Istruttori: 14.025355 an hour: 182.33, 210.38;
- Sanita' art. 47 c. 8 (PDF p. 70), art. 106 (PDF p. 150): 30%, at night 50%.
  Assistenti: 13.288 an hour: 172.74, 199.32;
- dirigenza funzioni centrali art. 71 c. 3 (PDF p. 71): 30%, at night 50% of
  the hour the caller states, 30.00: 390.00, 450.00;
- dirigenza sanitaria art. 8 c. 3 (PDF p. 13): 10 x 34.73, 10 x 40.07;
- Istruzione, ATA, table E1.7 (PDF p. 257): 10 x 18.15, 10 x 20.90;
- Universita' table B4 (PDF p. 24): 10 x 19.02, 10 x 21.94.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import Weekday
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_SUNDAY = date(2026, 11, 8)


@pytest.mark.parametrize(
    ("ccnl", "level", "hourly", "day", "night"),
    [
        pytest.param(ccnl, level, hourly, day, night, id=ccnl)
        for ccnl, level, hourly, day, night in (
            ("funzioni-locali-aran", "ISTRUTTORI", None, "182.33", "210.38"),
            ("sanita-aran", "ASSISTENTI", None, "172.74", "199.32"),
            (
                "dirigenza-funzioni-centrali-aran",
                "DIRIGENTE_SANITARIO",
                "30.00",
                "390.00",
                "450.00",
            ),
            (
                "dirigenza-sanitaria-area-sanita-aran",
                "DIRIGENTE",
                None,
                "347.30",
                "400.70",
            ),
            (
                "dirigenza-sanitaria-medico-veterinaria-aran",
                "DIRIGENTE",
                None,
                "347.30",
                "400.70",
            ),
            ("istruzione-ricerca-aran", "ASSISTENTE", None, "181.50", "209.00"),
            ("universita-aran", "COLLABORATORE", None, "190.20", "219.40"),
        )
    ],
)
def test_the_sunday_overtime_of_the_public_sector(
    ccnl: str, level: str, hourly: str | None, day: str, night: str
) -> None:
    """The rates of the festive overtime, by day and at night."""
    paid = []
    for kind in (OvertimeKind.SUNDAY, OvertimeKind.NIGHT_SUNDAY):
        rate = None if hourly is None else Decimal(hourly)
        result = run(
            "regular",
            11,
            ccnl=ccnl,
            events=(OvertimeEvent(_SUNDAY, Decimal(10), rate, kind=kind),),
            weekly_rest_day=Weekday.TUESDAY,
            employment={"level_code": level},
        )
        paid.append(
            sum(
                (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
            )
        )
    assert paid == [Decimal(day), Decimal(night)]
