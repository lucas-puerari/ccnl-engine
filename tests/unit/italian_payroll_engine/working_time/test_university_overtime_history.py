"""Check the university rate in force on the event date."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

pytestmark = pytest.mark.census("universita-aran")
_AGREEMENT = load_ccnl("universita-aran")


@pytest.mark.parametrize(
    ("level", "kind", "old", "new"),
    [
        ("OPERATORE", OvertimeKind.WEEKDAY, "13.85", "14.74"),
        ("OPERATORE", OvertimeKind.NIGHT, "15.66", "16.67"),
        ("OPERATORE", OvertimeKind.NIGHT_HOLIDAY, "18.07", "19.23"),
        ("COLLABORATORE", OvertimeKind.WEEKDAY, "15.19", "16.13"),
        ("COLLABORATORE", OvertimeKind.HOLIDAY, "17.18", "18.23"),
        ("COLLABORATORE", OvertimeKind.NIGHT_HOLIDAY, "19.82", "21.04"),
        ("FUNZIONARIO", OvertimeKind.WEEKDAY, "17.18", "18.25"),
        ("FUNZIONARIO", OvertimeKind.NIGHT, "19.42", "20.62"),
        ("FUNZIONARIO", OvertimeKind.NIGHT_HOLIDAY, "22.41", "23.80"),
    ],
)
def test_overtime_cutover(level: str, kind: OvertimeKind, old: str, new: str) -> None:
    """Keep the old rate until the day after signature."""
    bands = CCNLOvertimeBands.of(_AGREEMENT, 2025, level)
    for day, expected in ((23, old), (24, new)):
        event = OvertimeEvent(date(2025, 12, day), Decimal(10), kind=kind)
        rate = resolve_overtime_rate(event, bands)
        assert rate.hourly_amount == Decimal(expected)


def test_december_rates_end_with_the_calendar_year() -> None:
    """December 2025 B4 p. 55 to July 2026 B4 p. 24: EUR 18.25 to EUR 19.04."""
    for day, expected in (
        (date(2025, 12, 31), "18.25"),
        (date(2026, 1, 1), "19.04"),
    ):
        bands = CCNLOvertimeBands.of(_AGREEMENT, day.year, "FUNZIONARIO")
        rate = resolve_overtime_rate(OvertimeEvent(day, Decimal(1)), bands)
        assert rate.hourly_amount == Decimal(expected)


@pytest.mark.parametrize("level", ["CEL", "ELEVATA_PROFESSIONALITA"])
def test_unpriced_profiles(level: str) -> None:
    """Do not borrow a rate from another classification."""
    bands = CCNLOvertimeBands.of(_AGREEMENT, 2025, level)
    event = OvertimeEvent(date(2025, 12, 23), Decimal(10))
    with pytest.raises(MissingRuleError, match="in force on that date"):
        resolve_overtime_rate(event, bands)
