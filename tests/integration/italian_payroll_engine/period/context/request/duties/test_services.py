"""Hours of a month worked on the duties of a higher level, March 2026.

Case di cura private (AIOP-ARIS) pays a monthly wage over 156 hours: level C
1,803.61, C1 1,857.14, D 1,953.87, D2 2,084.77, DS 2,101.08; the indemnity of
a healthcare coordinator of D2 is 129.11.  Edilizia ANCE pays operai by the
hour over 173, the custodi D2 over 208.  Portieri (Confedilizia) print the
hour of the base salary cut to three places: B1, 1,519.10 over 173.
"""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.inputs import (
    LevelHours,
)
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)


def test_a_custode_on_level_three_is_paid_each_hour_on_its_divisor() -> None:
    """160 h at 5.17, and 40 h at 8.40, the hour of 1,452.56 / 173 in cents."""
    result = building_payslip(
        "edilizia-ance D2 operaio", hours=200, at_levels=(LevelHours("3", Decimal(40)),)
    )
    (base,) = [i for i in result.pay_items if i.item_id.startswith("base_salary_2026")]
    # 827.20 + 336.00.
    assert base.amount == Decimal("1163.20")
