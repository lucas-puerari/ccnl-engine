"""SMI signed 2022 PDF pp. 135, 137, 161, 163 and 66.

Renewal p. 37: January 2026 base monthly pay is EUR 1,469.68 at
level 1, EUR 1,760.02 at level 2, EUR 1,853.17 at level 3.
After 12 months sewing-thread packaging gains EUR 290.34/month;
after 18 months wool weaving-machine work gains EUR 93.15/month.
Art. 44 B includes national additional elements' indirect-pay effects
in the additions themselves, so a paid overtime hour is not added again
to the EUR 1,853.17 year-end thirteenth.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation import (
    test_textile_smi_category_rows_text as category_cases,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

pytestmark = pytest.mark.census("tessile-smi")


def test_sewing_thread_packaging_twelve_months() -> None:
    """2022 pp. 161, 163: first 12 months in level 1, then level 2."""
    role = frozenset({"sewing_thread_packaging"})
    assert category_cases._base("1", role, date(2025, 4, 1)) == Decimal("1469.68")
    assert category_cases._base("1", role, date(2025, 3, 1)) == Decimal("1760.02")
    assert category_cases._base("1", frozenset(), date(2025, 3, 1)) == Decimal(
        "1469.68"
    )


def test_wool_weaving_eighteen_months() -> None:
    """2022 pp. 135, 137: first 18 months in level 2, then level 3."""
    role = frozenset({"wool_weaving_machine"})
    assert category_cases._base("2", role, date(2024, 10, 1)) == Decimal("1760.02")
    assert category_cases._base("2", role, date(2024, 9, 1)) == Decimal("1853.17")
    assert category_cases._base("2", frozenset(), date(2024, 9, 1)) == Decimal(
        "1760.02"
    )


def test_overtime_is_not_repeated_in_indirect_pay() -> None:
    """Art. 44 B, p. 66: national additional pay already includes indirect effects."""
    extra = OvertimeEvent(date(2026, 12, 10), Decimal(1), multiplier=Decimal("1.35"))
    regular = run(
        12,
        extra,
        ccnl="tessile-smi",
        level="3",
        year=2026,
        hired=date(2026, 1, 1),
        roles=frozenset(),
        funds=frozenset(),
    )
    christmas = run(
        12,
        extra,
        ccnl="tessile-smi",
        level="3",
        year=2026,
        hired=date(2026, 1, 1),
        thirteenth=True,
        roles=frozenset(),
        funds=frozenset(),
        category=WorkerCategory.OPERAIO,
    )
    assert [
        item.amount for item in regular.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("14.46")]  # 1,853.17 / 173 x 1.35
    assert [
        item.amount
        for item in christmas.pay_items
        if item.item_id.startswith("base_salary")
    ] == [Decimal("1853.17")]
    assert [
        item.amount for item in christmas.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("14.46")]
    # The current event remains its own direct payment, not a component of
    # the EUR 1,853.17 indirect-pay base.
