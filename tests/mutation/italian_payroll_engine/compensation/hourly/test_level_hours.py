"""Hours of an operaio on the duties of a higher level, March 2026.

Edilizia ANCE Art. 3: they are paid at that level.  Level 3 is 1,452.56 and
519.16, level 4 1,564.31 and 521.25, over 173; the custodi D2 and D1 are 5.17 and
5.81 an hour, over 208.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import ContributableHours, LevelHours
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_AT_4 = (LevelHours("4", Decimal(40)),)
_THIRD = "edilizia-ance 3 operaio"


def _amount(result: PeriodResult, name: str) -> Decimal:
    (found,) = [i for i in result.pay_items if i.item_id.startswith(f"{name}_2026")]
    return found.amount


def test_the_percentages_are_on_the_pay_of_each_level() -> None:
    """15% of (1,971.72 x 136 + 2,085.56 x 40) / 173, and 4.95% of 2,032.40."""
    result = building_payslip(
        f"{_THIRD} armamento_ferroviario", hours=176, at_levels=_AT_4
    )
    assert _amount(result, "base_salary") == Decimal("1504.00")
    assert _amount(result, "cantiere_ferroviario") == Decimal("304.83")
    assert _amount(result, "riposi_annui") == Decimal("100.60")


def test_two_levels_with_the_divisor_of_the_custodi() -> None:
    """160 hours at 5.17 and 40 at 5.81: 827.20 and 232.40."""
    result = building_payslip(
        "edilizia-ance D2 operaio",
        hours=200,
        at_levels=(LevelHours("D1", Decimal(40)),),
    )
    assert _amount(result, "base_salary") == Decimal("1059.60")


def test_the_levels_are_stated_on_the_hours_worked_alone() -> None:
    """The hours the contributions are on say nothing of the duties."""
    with pytest.raises(InvalidInputError, match="not in contributable_hours"):
        building_payslip(
            _THIRD,
            hours=176,
            contributable=ContributableHours(Decimal(176), at_levels=_AT_4),
        )
    with pytest.raises(InvalidInputError, match="cannot say at which level"):
        building_payslip(
            _THIRD,
            hours=176,
            at_levels=_AT_4,
            contributable=ContributableHours(Decimal(160)),
        )
