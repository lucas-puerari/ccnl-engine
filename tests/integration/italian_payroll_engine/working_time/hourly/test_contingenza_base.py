"""The hourly base of minimo, increments and contingenza (Terme art. 24 c. XII).

"minimo tabellare, eventuale superminimo, eventuali scatti di anzianità ed
eventuale terzo elemento) più la contingenza": the EDR of 10.32 is not listed.
Level 5 in March 2026, four increments: 940.47 + 45.44 + 513.32 = 1,499.23; an
ordinary Sunday (c. X) on paga base and contingenza alone, 1,453.79.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    HolidayWorkEvent,
    OvertimeEvent,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import IndividualElement, WorkerCategory
from italian_payroll_engine.working_time.inputs import HolidayWorkKind, ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import march_run

pytestmark = pytest.mark.census("aziende-termali-federterme")

_DAY, _SUNDAY = date(2026, 3, 10), date(2026, 3, 8)
_EIGHT = Decimal(8)
_ON_SUNDAY = HolidayWorkEvent(_SUNDAY, hours=_EIGHT, kind=HolidayWorkKind.SUNDAY)
_NIGHT_SHIFT = ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT)
_SUPERMINIMO = (IndividualElement("superminimo", Decimal(100)),)


@pytest.mark.parametrize(
    ("event", "elements", "amount"),
    [
        pytest.param(_ON_SUNDAY, (), "6.71", id="sunday"),
        pytest.param(_NIGHT_SHIFT, (), "10.38", id="night-shift"),
        pytest.param(_NIGHT_SHIFT, _SUPERMINIMO, "11.07", id="superminimo"),
        pytest.param(
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.DAY),
            (),
            "4.53",
            id="day-shift",
        ),
        pytest.param(OvertimeEvent(_DAY, Decimal(2)), (), "24.34", id="overtime"),
        pytest.param(
            OvertimeEvent(_DAY, Decimal(2)), _SUPERMINIMO, "25.95", id="overtime-super"
        ),
    ],
)
def test_the_base_of_each_premium(
    event: HolidayWorkEvent | ShiftWorkEvent | OvertimeEvent,
    elements: tuple[IndividualElement, ...],
    amount: str,
) -> None:
    """Eight hours of ordinary work, or two of overtime.

    - the ordinary Sunday 1,453.79 / 173.33 x 8 x 0.10;
    - the night shift 1,499.23 / 173.33 x 8 x 0.15, a superminimo of 100
      counted;
    - the day shift 6.5% "sulla retribuzione" (art. 25 II), the EDR counted:
      1,509.55 / 173.33 x 8 x 0.065;
    - the hour of overtime with the EDR and its 40% without: 2 x 1,509.55 /
      173.33 + 2 x 0.40 x 1,499.23 / 173.33.
    """
    result = march_run(
        "aziende-termali-federterme",
        "5",
        WorkerCategory.OPERAIO,
        event,
        elements=elements,
    )

    paid = [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]
    assert paid == [Decimal(amount)]


def test_the_decision_lists_the_elements() -> None:
    """Minimo, increments and contingenza, no EDR."""
    result = march_run(
        "aziende-termali-federterme", "5", WorkerCategory.OPERAIO, _NIGHT_SHIFT
    )
    (decision,) = (
        d for d in result.decisions if d.reason_code == "ccnl_supplement_applied"
    )

    bases = {k: v for k, v in decision.inputs.items() if k.startswith("hourly_base[")}
    assert bases == {
        "hourly_base[base_salary]": Decimal("940.47"),
        "hourly_base[seniority]": Decimal("45.44"),
        "hourly_base[CONTINGENZA]": Decimal("513.32"),
    }
