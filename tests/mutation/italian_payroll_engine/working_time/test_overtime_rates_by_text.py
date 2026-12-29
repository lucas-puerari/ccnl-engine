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

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.models import WorkKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    overtime_issues,
    resolve_overtime_rate,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

_DAY = date(2026, 3, 10)
_TESSILE = ("tessile-moda-artigianato-confartigianato", "3")
_ORAFI = ("orafi-argentieri-industria-federorafi", "3")
_PORTIERI = "portieri-fabbricati-confedilizia"
_DIRIGENZA = "dirigenza-funzioni-centrali-aran"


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


def _bands(slug: str, level: str | None = None) -> CCNLOvertimeBands:
    return CCNLOvertimeBands.of(load_ccnl(slug), 2026, level)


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


@pytest.mark.parametrize(
    ("in_shift", "tier", "pay"),
    [
        (False, "OT_NOTTURNO_EXTRA", "47.00"),
        (True, "OT_NOTTURNO_TURNI_EXTRA", "44.00"),
    ],
)
def test_orafi_night_tier_past_the_second_daily_hour(
    in_shift: bool, tier: str, pay: str
) -> None:
    """Past two daily overtime hours 30% plus the night premium.

    Three hours at EUR 10: 2 x 15.50 + 16.00 = 47.00; in rotating shifts
    2 x 14.50 + 15.00 = 44.00.
    """
    event = OvertimeEvent(
        _DAY,
        Decimal(3),
        Decimal(10),
        kind=OvertimeKind.NIGHT,
        in_periodic_shift=in_shift,
    )
    rate = resolve_overtime_rate(event, _bands(_ORAFI[0], _ORAFI[1]))
    assert round(Decimal(30) * rate.multiplier, 2) == Decimal(pay)
    assert [(b.code, hours) for b, _, hours in rate.slices][-1] == (tier, Decimal(1))
    assert not overtime_issues(event, rate)


def test_orafi_night_holiday_overtime_has_no_band() -> None:
    """The text prints no night-holiday overtime rate: the caller states it."""
    bands = _bands(_ORAFI[0], _ORAFI[1]).bands
    assert not [b for b in bands if WorkKind.NIGHT_HOLIDAY in b.applies_to_kinds]


@pytest.mark.census("dirigenza-funzioni-centrali-aran")
@pytest.mark.parametrize(
    ("day", "multiplier"),
    [(date(2020, 3, 9), "1.50"), (date(2021, 6, 1), "1.50")],
)
def test_dirigenza_night_holiday_overtime_from_march_2020(
    day: date, multiplier: str
) -> None:
    """Art. 71 c. 3 of the CCNL of 9 March 2020 sets the 50% with the others."""
    event = OvertimeEvent(day, Decimal(1), Decimal(30), kind=OvertimeKind.NIGHT_HOLIDAY)
    rate = resolve_overtime_rate(event, _bands(_DIRIGENZA, "DIRIGENTE_SANITARIO"))
    assert rate.multiplier == Decimal(multiplier)
    assert rate.band is not None
    assert rate.band.code == "OT_NOTTURNO_FESTIVO"


def test_dirigenza_has_no_night_holiday_rate_before_the_ccnl() -> None:
    """No earlier text is stored: the day before the signing has no band."""
    event = OvertimeEvent(
        date(2020, 3, 8), Decimal(1), Decimal(30), kind=OvertimeKind.NIGHT_HOLIDAY
    )
    with pytest.raises(MissingRuleError, match="no first-tier percentage"):
        resolve_overtime_rate(event, _bands(_DIRIGENZA, "DIRIGENTE_SANITARIO"))


@pytest.mark.parametrize("level", ["PRIMA_FASCIA", "SECONDA_FASCIA"])
def test_dirigenza_general_fasce_have_no_art_71_band(level: str) -> None:
    """Art. 71 overtime bands are limited to healthcare managers."""
    assert not _bands(_DIRIGENZA, level).bands


@pytest.mark.census("portieri-fabbricati-confedilizia")
@pytest.mark.parametrize(
    ("level", "multiplier", "code", "tiers"),
    [
        ("A1", "1.15", "OT_DIURNO", ["OT_DIURNO_DALLA_10"]),
        ("A2", "1.15", "OT_DIURNO", ["OT_DIURNO_DALLA_10"]),
        ("D1", "1.15", "OT_DIURNO", ["OT_DIURNO_DALLA_10"]),
        ("D4", "1.15", "OT_DIURNO", ["OT_DIURNO_DALLA_10"]),
        ("B1", "1.20", "OT_DIURNO_PROFILI_B_C", []),
        ("B5", "1.20", "OT_DIURNO_PROFILI_B_C", []),
        ("C3", "1.20", "OT_DIURNO_PROFILI_B_C", []),
        ("C4", "1.20", "OT_DIURNO_PROFILI_B_C", []),
        ("C4_PRIMO_IMPIEGO", "1.20", "OT_DIURNO_PROFILI_B_C", []),
    ],
)
def test_portieri_daytime_overtime_by_profile(
    level: str, multiplier: str, code: str, tiers: list[str]
) -> None:
    """Arts. 53 and 72: 15% then 20% from the 10th hour; arts. 61, 63: 20%."""
    event = OvertimeEvent(_DAY, Decimal(1), Decimal(10))
    rate = resolve_overtime_rate(event, _bands(_PORTIERI, level))
    assert rate.band is not None
    assert (rate.multiplier, rate.band.code) == (Decimal(multiplier), code)
    assert [b.code for b, _ in rate.tiers] == tiers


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


@pytest.mark.parametrize("level", ["C1", "C2"])
def test_portieri_c1_c2_have_no_overtime_band(level: str) -> None:
    """Art. 62 c. 2: no hours limit, so the supplementary hours alone (art. 67)."""
    assert [b.code for b in _bands(_PORTIERI, level).bands] == ["OT_SUPPLEMENTARE"]
