"""Weekly overtime thresholds count the hours already worked in the week.

The bands of these CCNLs stored the count of overtime hours (5, 8, 9) where
``OvertimeEvent.weekly_hours_before`` is compared with the total weekly hours,
so the higher band was paid from the first overtime hour.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import (
    overtime_issues,
    resolve_overtime_rate,
)

_DAY = date(2026, 6, 10)


def _bands(slug: str, level: str | None = None) -> CCNLOvertimeBands:
    if level is not None:
        return CCNLOvertimeBands.of(load_ccnl(slug), 2026, level)
    rules = load_ccnl(slug).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    # The main sector, as a run stating no sub-sector.
    bands = rules.time_supplements.overtime_bands
    return CCNLOvertimeBands(
        tuple(b for b in bands if not b.subsectors and b.role is None)
    )


def _event(
    hours: str,
    before: str | None,
    kind: OvertimeKind = OvertimeKind.WEEKDAY,
    *,
    non_occasional: bool = False,
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        Decimal(hours),
        Decimal(10),
        kind=kind,
        weekly_hours_before=None if before is None else Decimal(before),
        non_occasional=non_occasional,
    )


@pytest.mark.parametrize(
    ("slug", "before", "hours", "pay", "codes"),
    [
        # Art. 12 c. 4: 18% to the 48th hour, 25% the 49th, 35% after.
        (
            "gomma-plastica-federazione-gomma-plastica",
            "47",
            "3",
            "37.80",
            ["OT_DIURNO", "OT_DIURNO_49", "OT_DIURNO_OLTRE"],
        ),
        (
            "gomma-plastica-federazione-gomma-plastica",
            "40",
            "1",
            "11.80",
            ["OT_DIURNO"],
        ),
        # Art. 36: 35% for the first 5 weekly overtime hours, 45% after.
        ("tessile-smi", "44", "2", "28.00", ["OT_DIURNO", "OT_DIURNO_EXTRA"]),
        ("tessile-smi", "40", "1", "13.50", ["OT_DIURNO"]),
        # Art. 28 c. 2: 1.10 from 37h40' to 39h, 1.25 from 39h.
        (
            "energia-petrolio-confindustria",
            "38",
            "2",
            "23.50",
            ["OT_DIURNO", "OT_DIURNO_EXTRA"],
        ),
        # Art. 15 c. 4: 10% from the 41st to the 44th hour, 25% after.
        (
            "lavoro-domestico-non-convivente",
            "43",
            "2",
            "23.50",
            ["OT_DIURNO", "OT_DIURNO_EXTRA"],
        ),
        # Art. 67: 30% for the first 8 weekly overtime hours on 40, 40% after.
        (
            "lavanderie-industriali-assosistema",
            "47",
            "2",
            "27.00",
            ["OT_DIURNO", "OT_DIURNO_OLTRE_8"],
        ),
        # Art. 44: 33% up to 48 weekly hours, 34% past them.
        (
            "radiotelevisive-televisivo",
            "47",
            "2",
            "26.70",
            ["OT_DIURNO", "OT_DIURNO_OLTRE_48"],
        ),
        # Art. 43 Tessile/Moda: 30% for the first 4 hours, 35% after.
        (
            "tessile-moda-artigianato-confartigianato",
            "43",
            "2",
            "26.50",
            ["OT_DIURNO", "OT_DIURNO_EXTRA"],
        ),
    ],
)
def test_weekly_tier_starts_after_the_total_weekly_hours(
    slug: str, before: str, hours: str, pay: str, codes: list[str]
) -> None:
    """At EUR 10/h the pay splits at the total weekly hours of the text.

    Non-occasional overtime, so the daily tier of occasional overtime
    (radiotelevisive art. 44) stays out.
    """
    event = _event(hours, before, non_occasional=True)
    # Energia art. 28: the quadri, level 1, have bands of their own.
    level = "2-1" if slug == "energia-petrolio-confindustria" else None
    rate = resolve_overtime_rate(event, _bands(slug, level))
    assert Decimal(hours) * Decimal(10) * rate.multiplier == Decimal(pay)
    assert [slice_[0].code for slice_ in rate.slices] == codes
    assert not overtime_issues(event, rate)


@pytest.mark.census("panificazione-assipan")
def test_panificazione_pays_thirty_percent_from_the_41st_hour() -> None:
    """Art. 33: one 30% rate; the 20% tier ended on 1 February 2024."""
    event = _event("2", "40")
    rate = resolve_overtime_rate(event, _bands("panificazione-assipan"))
    assert rate.multiplier == Decimal("1.3")
    assert [slice_[0].code for slice_ in rate.slices] == ["OT_DIURNO"]


@pytest.mark.parametrize(
    ("slug", "level", "kind", "base", "daily"),
    [
        # Art. 53 c. 2: 15% to the 9th hour of the day, 20% from the 10th.
        (
            "portieri-fabbricati-confedilizia",
            "A1",
            OvertimeKind.WEEKDAY,
            "1.15",
            "OT_DIURNO_DALLA_10",
        ),
        # Art. 24 row 7: past 8 hours of work on a holiday, 100% at night.  The
        # rest day of the run is unknown, so are the hours before.
        (
            "aziende-termali-federterme",
            "2",
            OvertimeKind.NIGHT_HOLIDAY,
            "1.65",
            "OT_FESTIVO_NOTTURNO",
        ),
    ],
)
def test_a_tier_on_the_hours_worked_in_the_day_is_reported(
    slug: str, level: str, kind: OvertimeKind, base: str, daily: str
) -> None:
    """Nothing says the hours worked in the day: the tier is reported."""
    event = _event("10", "40", kind)
    bands = _bands(slug, level)
    if slug.startswith("aziende"):
        bands = replace(
            bands,
            bands=tuple(
                b
                for b in bands.bands
                if not b.categories or WorkerCategory.IMPIEGATO in b.categories
            ),
        )
    rate = resolve_overtime_rate(event, bands)
    assert rate.multiplier == Decimal(base)
    assert [band.code for band, _ in rate.tiers] == [daily]
    assert {issue.code for issue in overtime_issues(event, rate)} == {
        "overtime_tier_not_applied"
    }


@pytest.mark.parametrize(
    ("kind", "before", "multiplier"),
    [
        (OvertimeKind.NIGHT, None, "1.30"),
        (OvertimeKind.HOLIDAY, None, "1.30"),
        (OvertimeKind.NIGHT_HOLIDAY, None, "1.50"),
        (OvertimeKind.NIGHT_HOLIDAY, "30", "1.50"),
    ],
)
def test_funzioni_centrali_night_or_holiday_bands(
    kind: OvertimeKind, before: str | None, multiplier: str
) -> None:
    """Art. 71 c. 3: 30% night or holiday, 50% night holiday, at any hour."""
    event = _event("1", before, kind)
    rate = resolve_overtime_rate(
        event, _bands("dirigenza-funzioni-centrali-aran", "DIRIGENTE_SANITARIO")
    )
    assert rate.multiplier == Decimal(multiplier)
    assert not overtime_issues(event, rate)
