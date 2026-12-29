"""Portieri Confedilizia: supplementary hours, elastic clause, night, Sunday.

Agreement of 30 October 2025.  Art. 57 c. 5 (PDF p. 46), as arts. 67 and 76:
supplementary work at "la normale paga oraria maggiorata del 27%", raised by the
premium of the night, Sunday or holiday; note: "i relativi compensi non saranno
utili in alcun caso per la determinazione del T.F.R.".  Art. 58 c. 5 (p. 47), as
arts. 68 and 77: "un'indennità pari al 5% della retribuzione globale di fatto"
for the elastic clause.  Art. 53 cc. 3-4 (p. 44): 30% at night, 40% on a Sunday
or a holiday.  Arts. 44 c. 4 and 57 c. 6 send the porters with lodging to art. 53.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import WeeklyHours
from tests.knowledge.italian_payroll_engine.portieri_cases import item, month

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_DAY = date(2026, 4, 14)
_SUNDAY = date(2026, 4, 12)
_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


def _hours(count: int, kind: OvertimeKind) -> OvertimeEvent:
    return OvertimeEvent(_DAY, Decimal(count), kind=kind)


@pytest.mark.parametrize(
    ("premium", "paid", "tfr"),
    [
        (
            HolidayWorkEvent(_SUNDAY, hours=Decimal(5), kind=HolidayWorkKind.SUNDAY),
            "17.80",
            "52.79",
        ),
        (NightShiftEvent(_DAY, hours=Decimal(5)), "13.35", "52.81"),
    ],
    ids=["sunday", "night"],
)
def test_supplementary_hours(premium: WorkEvent, paid: str, tfr: str) -> None:
    """Five hours of a half-time C4: 5 x 1,539.27 / 173 x 1.27 = 56.50.

    The premium adds 40% or 30% of the plain hour, 8.8975: 17.80 and 13.35.
    The TFR counts neither: 769.64 / 13.5 = 57.01, less 0.50% of the pay INPS
    counts, 843.94 or 839.49.
    """
    result = month("C4", 4, _hours(5, OvertimeKind.SUPPLEMENTARY), premium, **_HALF)  # type: ignore[arg-type]

    assert item(result, "2026-04-regular_evt0") == Decimal("56.50")
    assert item(result, "2026-04-regular_evt1") == Decimal(paid)
    assert item(result, "tfr_") == Decimal(tfr)


def test_a_cleaner_has_overtime_beyond_the_agreed_hours() -> None:
    """Profiles B have no supplementary hours (art. 61): 5 x 8.9809 x 1.20."""
    result = month("B1", 4, _hours(5, OvertimeKind.WEEKDAY), **_HALF)  # type: ignore[arg-type]

    assert item(result, "2026-04-regular_evt0") == Decimal("53.89")


def test_the_overtime_of_a_porter_with_lodging() -> None:
    """Two hours of an A2: 2 x 1,260.42 / 208 x 1.15 = 13.94."""
    result = month("A2", 4, _hours(2, OvertimeKind.WEEKDAY))

    assert item(result, "2026-04-regular_evt0") == Decimal("13.94")


@pytest.mark.parametrize(
    ("level", "paid"), [("A3", "68.97"), ("C1", "121.89"), ("B1", None)]
)
def test_the_elastic_clause(level: str, paid: str | None) -> None:
    """5% of 1,379.32; of 2,236.10 + 46.66 + 155.00 of a C1; none for a B."""
    result = month(level, 4, roles=frozenset({"clausola_elastica"}))

    expected = None if paid is None else Decimal(paid)
    assert item(result, "allowance_CLAUSOLA_ELASTICA") == expected


@pytest.mark.parametrize(
    ("event", "premium", "hours"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "16.98", None),
        (
            HolidayWorkEvent(_SUNDAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            "22.63",
            None,
        ),
        (
            HolidayWorkEvent(
                date(2026, 4, 25), hours=Decimal(8), kind=HolidayWorkKind.HOLIDAY
            ),
            "22.63",
            "56.59",
        ),
    ],
    ids=["night", "sunday", "holiday"],
)
def test_the_ordinary_hours_with_a_premium(
    event: WorkEvent, premium: str, hours: str | None
) -> None:
    """Eight hours of an A3 at 1,379.32 / 195 = 7.0734: 30%, 40% and 40%.

    A worked holiday pays its hours too, 56.59.
    """
    result = month("A3", 4, event)
    paid = {i.item_id: i.amount for i in result.pay_items}

    assert paid["2026-04-regular_evt0"] == Decimal(premium)
    due = None if hours is None else Decimal(hours)
    assert paid.get("2026-04-regular_evt0_hours") == due
