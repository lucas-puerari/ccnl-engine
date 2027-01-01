"""Overtime rates read again on the signed texts, paid through the engine.

- Tessile-moda artigianato art. 43 (PDF p. 77): night, holiday and
  night-holiday overtime 50%; Sundays are festivi.
- Orafi argentieri art. 6 (PDF pp. 80-81): no night-overtime rate, so the
  overtime premium (25%, 30% past the second daily hour) adds to the 22-6
  premium (30%, 20% in rotating shifts); holiday overtime 55%, Sundays too;
  Saturday overtime of a five-day week 40%.
- Dirigenza funzioni centrali art. 71 c. 3: 50% night-holiday overtime from
  the CCNL of 9 March 2020.
- Portieri art. 53 c. 2 and art. 72 c. 2: 15% to the 9th hour of the day for
  profiles A and D; arts. 61 and 63: a flat 20% for profiles B and C; night
  overtime 40% for all of them.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)

_DAY = date(2026, 3, 10)
_TESSILE = ("tessile-moda-artigianato-confartigianato", "3")
_ORAFI = ("orafi-argentieri-industria-federorafi", "3")
_PORTIERI = "portieri-fabbricati-confedilizia"


def _paid(
    ccnl: tuple[str, str],
    kind: OvertimeKind,
    *,
    in_shift: bool | None = None,
) -> tuple[Decimal, str]:
    """Pay one overtime hour in a payroll run.

    Returns:
        The multiplier and the band code of the CCNL band applied.
    """
    event = OvertimeEvent(_DAY, Decimal(1), kind=kind, in_periodic_shift=in_shift)
    result = _run(event, ccnl=ccnl)
    (decision,) = [
        d for d in result.decisions if d.reason_code == "ccnl_overtime_band_applied"
    ]
    multiplier = decision.inputs["multiplier"]
    assert isinstance(multiplier, Decimal)
    return multiplier, str(decision.inputs["band_code"])


@pytest.mark.parametrize(
    ("kind", "multiplier", "code"),
    [
        (OvertimeKind.WEEKDAY, "1.30", "OT_DIURNO"),
        (OvertimeKind.NIGHT, "1.50", "OT_NOTTURNO"),
        (OvertimeKind.HOLIDAY, "1.50", "OT_FESTIVO"),
        (OvertimeKind.SUNDAY, "1.50", "OT_FESTIVO"),
        (OvertimeKind.REST_DAY, "1.50", "OT_FESTIVO"),
        (OvertimeKind.NIGHT_HOLIDAY, "1.50", "OT_NOTTURNO_FESTIVO"),
    ],
)
def test_tessile_moda_night_and_holiday_overtime_at_fifty(
    kind: OvertimeKind, multiplier: str, code: str
) -> None:
    """Art. 43: 50%, not the 33% and 35% of ordinary night and holiday work."""
    assert _paid(_TESSILE, kind) == (Decimal(multiplier), code)


@pytest.mark.parametrize(
    ("kind", "in_shift", "multiplier", "code"),
    [
        (OvertimeKind.NIGHT, False, "1.55", "OT_NOTTURNO"),
        (OvertimeKind.NIGHT, None, "1.55", "OT_NOTTURNO"),
        (OvertimeKind.NIGHT, True, "1.45", "OT_NOTTURNO_TURNI"),
        (OvertimeKind.HOLIDAY, None, "1.55", "OT_FESTIVO"),
        (OvertimeKind.SUNDAY, None, "1.55", "OT_FESTIVO"),
        (OvertimeKind.WEEKDAY, None, "1.25", "OT_DIURNO"),
        (OvertimeKind.SATURDAY, None, "1.40", "OT_SABATO"),
    ],
)
def test_orafi_night_overtime_adds_the_two_premiums(
    kind: OvertimeKind, in_shift: bool | None, multiplier: str, code: str
) -> None:
    """Art. 6: 25% plus 30% (20% in shifts) at night; 55% holiday; 40% Saturday."""
    assert _paid(_ORAFI, kind, in_shift=in_shift) == (Decimal(multiplier), code)


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("level", "multiplier", "code"),
    [("A1", "1.15", "OT_DIURNO"), ("B1", "1.20", "OT_DIURNO_PROFILI_B_C")],
)
def test_portieri_engine_pays_the_profile_rate(
    level: str, multiplier: str, code: str
) -> None:
    """The level of the employment picks the band in a payroll run."""
    assert _paid((_PORTIERI, level), OvertimeKind.WEEKDAY) == (
        Decimal(multiplier),
        code,
    )


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize("level", ["A1", "A9", "B2", "C3", "D2"])
def test_portieri_night_overtime_at_forty(level: str) -> None:
    """Arts. 53 c. 4, 61 c. 3, 63 c. 3, 72 c. 4: 40% if straordinario."""
    assert _paid((_PORTIERI, level), OvertimeKind.NIGHT) == (
        Decimal("1.40"),
        "OT_NOTTURNO",
    )
