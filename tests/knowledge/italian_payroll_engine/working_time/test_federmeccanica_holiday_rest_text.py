"""Federmeccanica 22 November 2025, art. 7: overtime of a holiday of the week.

PDF pp. 120-121: "e) straordinario festivo 55%", "f) straordinario festivo con
riposo compensativo 35%", "l) straordinario notturno festivo 75%" (65% in
shifts), "m) straordinario notturno festivo con riposo compensativo 55%" (50%
in shifts), "da corrispondersi oltre alla normale retribuzione".

C3, minimo 2,211.43 and one scatto 29.64: 2,241.07 / 173 = 12.954162 an hour.
Four hours:
- with the rest x 1.35 = 69.95, at night x 1.55 = 80.32, in shifts x 1.50 = 77.72;
- without it x 1.55 = 80.32, at night x 1.75 = 90.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid, run

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

#: Tuesday 8 December 2026, the Immacolata.
_HOLIDAY = date(2026, 12, 8)


@pytest.mark.parametrize(
    ("kind", "shifts", "amount"),
    [
        pytest.param(
            OvertimeKind.HOLIDAY_COMPENSATORY_REST, False, "69.95", id="day-with-rest"
        ),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
            False,
            "80.32",
            id="night-with-rest",
        ),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY_COMPENSATORY_REST,
            True,
            "77.72",
            id="night-with-rest-shifts",
        ),
        pytest.param(OvertimeKind.HOLIDAY, False, "80.32", id="day-without-rest"),
        pytest.param(
            OvertimeKind.NIGHT_HOLIDAY, False, "90.68", id="night-without-rest"
        ),
    ],
)
def test_the_overtime_of_a_holiday_of_the_week(
    kind: OvertimeKind, shifts: bool, amount: str
) -> None:
    """Rows e), f), l) and m) on 8 December."""
    event = OvertimeEvent(_HOLIDAY, Decimal(4), kind=kind, in_periodic_shift=shifts)
    assert paid(run(12, event), "_evt0") == Decimal(amount)
