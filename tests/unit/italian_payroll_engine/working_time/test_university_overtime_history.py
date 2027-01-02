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
        ("OPERATORE", OvertimeKind.WEEKDAY, "15.07", "14.74"),
        ("OPERATORE", OvertimeKind.NIGHT, "17.04", "16.67"),
        ("OPERATORE", OvertimeKind.NIGHT_HOLIDAY, "19.66", "19.23"),
        ("COLLABORATORE", OvertimeKind.WEEKDAY, "16.48", "16.13"),
        ("COLLABORATORE", OvertimeKind.HOLIDAY, "18.63", "18.23"),
        ("COLLABORATORE", OvertimeKind.NIGHT_HOLIDAY, "21.49", "21.04"),
        ("FUNZIONARIO", OvertimeKind.WEEKDAY, "18.64", "18.25"),
        ("FUNZIONARIO", OvertimeKind.NIGHT, "21.07", "20.62"),
        ("FUNZIONARIO", OvertimeKind.NIGHT_HOLIDAY, "24.31", "23.80"),
    ],
)
def test_overtime_cutover(level: str, kind: OvertimeKind, old: str, new: str) -> None:
    """Use uprated Art. 86 until 23 December, then the signed flat table."""
    for day, expected in (
        (date(2024, 1, 1), new),
        (date(2024, 12, 31), new),
        (date(2025, 1, 1), old),
        (date(2025, 12, 23), old),
        (date(2025, 12, 24), new),
    ):
        bands = CCNLOvertimeBands.of(_AGREEMENT, day.year, level)
        event = OvertimeEvent(day, Decimal(10), kind=kind)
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
