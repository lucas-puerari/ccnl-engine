"""Unionmeccanica-Confapi 3 July 2017: part-time hours, and the TFR base.

Art. 4 B (pp. 33-34): supplementary hours at 10%, 20% past half of the yearly
hours; hours moved by an elastic clause 10%, added ones 15%.  Art. 77 (p.
171): out of the TFR the pay "oltre il normale orario di lavoro".

Level 5 with one scatto: 2,285.84, 13.21295 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NightShiftEvent, OvertimeEvent, OvertimeKind
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_DAY = date(2026, 9, 8)
_TFR = "tfr_2026-09-regular"


@pytest.mark.parametrize(
    ("kind", "before", "amount"),
    [
        pytest.param(OvertimeKind.SUPPLEMENTARY, "0", "145.34", id="supplementary"),
        pytest.param(OvertimeKind.SUPPLEMENTARY, "520", "158.56", id="past-the-half"),
        pytest.param(OvertimeKind.SUPPLEMENTARY, "515", "151.95", id="across-it"),
        pytest.param(OvertimeKind.ELASTIC_PLACEMENT, None, "13.21", id="moved"),
        pytest.param(OvertimeKind.ELASTIC_INCREASE, None, "151.95", id="added"),
    ],
)
def test_ten_hours_of_a_part_time(
    kind: OvertimeKind, before: str | None, amount: str
) -> None:
    """Ten hours, 132.13: x 1.10, x 1.20, the premium alone, x 1.15.

    Half of 1,040 hours a year is 520: past it the 20%.
    """
    event = OvertimeEvent(
        _DAY,
        Decimal(10),
        kind=kind,
        supplementary_hours_before=None if before is None else Decimal(before),
        agreed_annual_hours=None if before is None else Decimal(1040),
    )

    assert paid(run(9, event, week=(20, 40)), "_evt0") == Decimal(amount)


def test_the_month_of_a_part_time() -> None:
    """P. 33: half of each element at 20 hours of 40, and of the permits.

    2,245.87 / 2 = 1,122.94, 29.64 / 2 = 14.82, 10.33 / 2 = 5.17: 1,142.93.
    """
    result = run(9, week=(20, 40))
    balances = result.closing_state.accrual.leave.balances
    (permits,) = (b for b in balances if b.bucket is LeaveBucket.ROL)

    assert result.period_gross == Decimal("1142.93")
    assert permits.accrued_twelfths == 52


def test_what_enters_the_tfr() -> None:
    """The quota is the pay over 13.5 less 0.5% of the INPS base.

    A plain month: 169.32 - 11.43 = 157.89.  Overtime of 158.56 leaves the
    169.32 and raises the INPS base: 157.10.  Five regular nights of eight
    hours at 25%, 26.43 each: 2,417.99 / 13.5 - 12.09 = 167.02.
    """
    shifts = frozenset({"turnista"})
    nights = [
        NightShiftEvent(date(2026, 9, day), hours=Decimal(8), regular=True)
        for day in (7, 8, 9, 10, 11)
    ]
    extra = OvertimeEvent(_DAY, Decimal(10), non_occasional=True)

    assert paid(run(9), _TFR) == Decimal("157.89")
    assert paid(run(9, extra), _TFR) == Decimal("157.10")
    assert paid(run(9, *nights, roles=shifts), _TFR) == Decimal("167.02")
