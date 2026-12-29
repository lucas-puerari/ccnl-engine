"""Chimica-farmaceutica art. 3 D (PDF pp. 22-25): the part-time premiums.

D1 from July 2026, 20 hours of 40: 2,420.26 x 20 / 40 = 1,210.13 a month,
over 175 x 20 / 40 = 87.5, 13.83006 an hour.  Points 8 and 11: supplementary
hours and hours added or moved by an elastic clause 10%, 20% on the days of a
shorter notice than seven.  Four hours: 55.3202, and 5.53 or 11.06.

Points 10 and 11 (pp. 23-24): "part-time fino a quattro ore giornaliere: 50%
dell'orario annuo [...] fino a cinque [...] 30% [...] fino a sei [...] 20% [...] oltre
sei ore giornaliere: 10%"; "oltre i limiti quantitativi [...] una maggiorazione del
50%".

Point 20 (p. 25): "una indennità annua in cifra fissa (I.P.T.) da erogarsi in dodici
quote mensili [...]: hs x ROL x Rh / 40".  With 68 hours, 20 x 68 x 13.83006 / 40 =
470.22 a year, 39.19 a month; so many hours over the 2,100 of twelve months of 175.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.chimica_cases import month

pytestmark = pytest.mark.census("chimica-farmaceutica-federchimica")

_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


_OFFICE = {"category": WorkerCategory.IMPIEGATO}


def test_the_month_and_the_hour_of_a_part_time() -> None:
    """Half the monthly pay and the share of the hours of reduction."""
    result = month(9, employment=_HALF)

    assert result.period_gross == Decimal("1210.13") + Decimal("39.19")


@pytest.mark.parametrize(
    ("kind", "amount"),
    [
        (OvertimeKind.SUPPLEMENTARY, "60.85"),
        (OvertimeKind.ELASTIC_PLACEMENT, "5.53"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "11.06"),
        (OvertimeKind.ELASTIC_INCREASE, "60.85"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "66.38"),
    ],
    ids=["supplementary", "moved", "moved-short", "added", "added-short"],
)
def test_four_hours_outside_the_agreed_ones(kind: OvertimeKind, amount: str) -> None:
    """The moved hours take the premium alone, the others the hour too."""
    event = OvertimeEvent(
        date(2026, 9, 9),
        Decimal(4),
        kind=kind,
        supplementary_hours_before=Decimal(0),
        agreed_annual_hours=Decimal(1000),
    )
    result = month(9, events=(event,), employment=_HALF)
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == Decimal(amount)


@pytest.mark.parametrize(
    ("level", "sector", "weekly", "limit", "hour"),
    [
        ("D1", None, 20, 500, "13.83006"),
        ("D1", None, 25, 300, "13.83006"),
        ("D1", None, 30, 200, "13.83006"),
        ("D1", None, 35, 100, "13.83006"),
        ("D1", "fibre", 20, 500, "13.46434"),
        ("D1", "abrasivi", 20, 500, "12.52312"),
        ("D", "lubrificanti", 20, 500, "14.20000"),
    ],
    ids=[
        "four-hours",
        "five-hours",
        "six-hours",
        "seven-hours",
        "fibre",
        "abrasivi",
        "lubrificanti",
    ],
)
def test_the_supplementary_hours_past_the_share(
    level: str, sector: str | None, weekly: int, limit: int, hour: str
) -> None:
    """Of 1,000 agreed hours a year: four hours, two of them past the limit."""
    event = OvertimeEvent(
        date(2026, 9, 9),
        Decimal(4),
        kind=OvertimeKind.SUPPLEMENTARY,
        supplementary_hours_before=Decimal(limit - 2),
        agreed_annual_hours=Decimal(1000),
    )
    facts = {**_HALF, **_OFFICE, "weekly_hours": WeeklyHours(Decimal(weekly))}
    result = month(9, level, sector, events=(event,), employment=facts)
    (paid,) = (i.amount for i in result.pay_items if i.item_id.endswith("_evt0"))

    assert paid == pytest.approx(Decimal(hour) * Decimal("5.2"), abs=Decimal("0.01"))


@pytest.mark.parametrize(
    ("level", "sector", "roles", "amount"),
    [
        ("D1", None, (), "39.19"),
        ("D1", "fibre", (), "38.15"),
        ("D1", "abrasivi", (), "33.40"),
        ("D", "lubrificanti", (), "40.24"),
        ("D1", None, ("turno_semicontinuo",), "43.80"),
        ("D1", None, ("turno_3x7",), "0"),
        ("D1", None, ("rol_in_riposi",), "0"),
    ],
    ids=["D1", "fibre", "abrasivi", "lubrificanti", "semicontinuo", "3x7", "in-rest"],
)
def test_the_hours_of_reduction_are_paid(
    level: str, sector: str | None, roles: tuple[str, ...], amount: str
) -> None:
    """68 / 2,100 of the pay, 76 on the 3x5, 64 / 2,076 in the Abrasivi, then half."""
    facts = {**_OFFICE, "roles": frozenset(roles)}
    whole = month(9, level, sector, employment=facts)
    half = month(9, level, sector, employment={**_HALF, **facts})

    pay = (whole.period_gross / 2).quantize(Decimal("0.01"))
    assert half.period_gross - pay == Decimal(amount)


def _rol(roles: tuple[str, ...]) -> Decimal:
    result = month(9, employment={**_HALF, "roles": frozenset(roles)})
    balances = result.closing_state.accrual.leave.balances
    return sum(
        (b.accrued_twelfths for b in balances if b.bucket is LeaveBucket.ROL),
        Decimal(0),
    )


def test_the_hours_of_reduction_do_not_accrue() -> None:
    """34 a year for who agreed to take them, else none."""
    assert not _rol(())
    assert _rol(("rol_in_riposi",)) == 34


def test_the_allowance_is_not_in_the_tredicesima() -> None:
    """Twelve quotas a year."""
    result = month(12, kind="thirteenth", employment=_HALF)

    assert result.period_gross == Decimal("1210.13")
