"""Sunday overtime outside the weekly rest: its own band, else the weekday band.

- commercio-confcommercio and terziario-confesercenti (art. 149) and
  dmo-federdistribuzione (art. 132 c. 2): "le ore straordinarie di lavoro
  prestato nei giorni festivi o la domenica" are paid 30%, the OT_FESTIVO
  band (OT_DOMENICA of the three, the quadri apart), also when the weekly
  rest falls on another day (the fourth level);
- metalmeccanico-federmeccanica (art. 7 rows f and m): the Sunday is a
  festive day, and the overtime of a worker who rests on another day is
  "straordinario festivo con riposo compensativo", 35%, at night 55%;
- anas has no Sunday band: the engine pays the weekday or the night band,
  as art. 36 c. 2 makes that Sunday a working day.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_SUNDAY = date(2026, 3, 8)
#: Anas pays no overtime to its quadri: its bands name the other levels.
_LEVEL = {"anas": "B1"}


@pytest.mark.parametrize(
    ("slug", "level", "code", "multiplier"),
    [
        ("commercio-confcommercio", "4", "OT_DOMENICA", "1.30"),
        ("terziario-confesercenti", "IV", "OT_DOMENICA", "1.3"),
        ("dmo-federdistribuzione", "IV", "OT_DOMENICA", "1.30"),
        ("metalmeccanico-federmeccanica", "C3", "OT_FESTIVO_RIPOSO", "1.35"),
        ("anas", "B1", "OT_DIURNO", "1.30"),
    ],
    ids=["commercio", "confesercenti", "dmo", "metal", "anas_falls_back_on_weekday"],
)
def test_sunday_band(slug: str, level: str, code: str, multiplier: str) -> None:
    """The Sunday band applies where it exists, else the weekday band."""
    event = OvertimeEvent(
        _SUNDAY, Decimal(4), Decimal("12.00"), None, OvertimeKind.SUNDAY
    )
    bands = CCNLOvertimeBands.of(load_ccnl(slug), 2026, level)
    rate = resolve_overtime_rate(event, bands)

    assert rate.band is not None
    assert rate.band.code == code
    assert rate.multiplier == Decimal(multiplier)


@pytest.mark.parametrize(
    ("slug", "code", "multiplier"),
    [
        ("energia-petrolio-confindustria", "OT_NOTTURNO_DOMENICALE", "1.75"),
        ("metalmeccanico-federmeccanica", "OT_NOTTURNO_FESTIVO_RIPOSO", "1.55"),
        ("anas", "OT_NOTTURNO", "1.50"),
    ],
    ids=["energia", "metal", "anas_falls_back_on_night"],
)
def test_sunday_night_band(slug: str, code: str, multiplier: str) -> None:
    """Energia art. 28: "Notturno domenicale 1,75"; without a band, the night one."""
    event = OvertimeEvent(
        _SUNDAY, Decimal(4), Decimal("12.00"), None, OvertimeKind.NIGHT_SUNDAY
    )
    rate = resolve_overtime_rate(
        event, CCNLOvertimeBands.of(load_ccnl(slug), 2026, _LEVEL.get(slug))
    )

    assert rate.band is not None
    assert rate.band.code == code
    assert rate.multiplier == Decimal(multiplier)
