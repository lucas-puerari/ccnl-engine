"""The hour of who rotates: 1/156 in the week of the third shift, else 1/173."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import (
    OvertimeEvent,
    OvertimeKind,
)
from tests.knowledge.italian_payroll_engine.comunicazione_cases import artisan
from tests.knowledge.italian_payroll_engine.employment.builders import amounts

_DAY = date(2026, 3, 10)
_TEN = Decimal(10)


@pytest.mark.parametrize(
    ("third", "paid", "codes"),
    [
        (True, "168.10", ["overtime_tier_exception_not_checked"]),
        (
            None,
            "151.58",
            ["overtime_tier_exception_not_checked", "third_shift_week_unknown"],
        ),
    ],
    ids=["third-shift", "not-stated"],
)
def test_the_run_pays_the_week_and_keeps_its_other_notices(
    third: bool | None, paid: str, codes: list[str]
) -> None:
    """Ten hours at night, level 4: 1,808.56 over 156 or 173, at 1.45."""
    event = OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.NIGHT, third_shift_week=third)

    result = artisan(event)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]
    assert [i.code for i in result.issues if i.capability == "overtime"] == codes
