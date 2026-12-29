"""Allegato A, points 4 and 7, signed 2022 PDF pp. 199-201.

At level 3 in 2026 the inside hourly wage is EUR 1,853.17 / 173.
For sixty measured minutes at an attested 4.13% piecework share the
pay is EUR 11.15; an attested EUR 8 daily accessory adds EUR 1 for
sixty minutes (8 / 480 * 60), giving EUR 12.15. Two indispensable
night hours add 2 * 1,853.17 / 173 * 44% = EUR 9.43; two
indispensable holiday hours add 2 * 1,853.17 / 173 * 38% = EUR 8.14;
two hours both at night and on a holiday add 2 * 1,853.17 / 173 * 54%
= EUR 11.57. Each premium is a separate pay item. The 22% substitute,
7.4% TFR reserve, 0.5% incapacity and 2% expenses apply to tariff plus premium.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("facts", "expected"),
    [
        (
            HomeWorkFacts(
                Decimal(0),
                tariff_minutes=Decimal(60),
                piecework_share=Decimal("0.0413"),
            ),
            Decimal("11.15"),
        ),
        (
            HomeWorkFacts(
                Decimal(0),
                tariff_minutes=Decimal(60),
                piecework_share=Decimal("0.0413"),
                daily_ancillary=Decimal(8),
            ),
            Decimal("12.15"),
        ),
        (HomeWorkFacts(Decimal(100), night_hours=Decimal(2)), Decimal("9.43")),
        (HomeWorkFacts(Decimal(100), holiday_hours=Decimal(2)), Decimal("8.14")),
        (HomeWorkFacts(Decimal(100), night_holiday_hours=Decimal(2)), Decimal("11.57")),
    ],
    ids=[
        "minute-rate",
        "expense-divisor-480",
        "night-22-to-6",
        "holiday",
        "night-holiday",
    ],
)
def test_home_worker_tariff_and_indispensable_premiums(
    facts: HomeWorkFacts, expected: Decimal
) -> None:
    """The caller attests the tariff share and indispensable hours."""
    result = commercio_run(
        ccnl_id="tessile-smi",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), None),
        roles=frozenset({"lavorante_a_domicilio"}),
        facts=PeriodFacts(home_work=facts),
    )
    premium = facts.night_hours + facts.holiday_hours + facts.night_holiday_hours
    item = "allowance_home_work_night_holiday" if premium else "base_salary"
    assert [i.amount for i in result.pay_items if i.item_id.startswith(item)] == [
        expected
    ]
    if premium:
        assert [
            i.amount for i in result.pay_items if i.item_id.startswith("base_salary")
        ] == [Decimal("100.00")]
        whole = Decimal(100) + expected
        shares = []
        for prefix, share in (
            ("allowance_home_work_indirect", Decimal("0.22")),
            ("allowance_home_work_incapacity", Decimal("0.005")),
            ("allowance_home_work_expenses", Decimal("0.02")),
        ):
            amount = (whole * share).quantize(Decimal("0.01"))
            shares.append(amount)
            assert [
                i.amount for i in result.pay_items if i.item_id.startswith(prefix)
            ] == [amount]
        # The IVS deduction is rounded in the TFR calculation chain.
        expected_tfr = {
            Decimal("9.43"): Decimal("7.42"),
            Decimal("8.14"): Decimal("7.32"),
            Decimal("11.57"): Decimal("7.56"),
        }
        assert [i.amount for i in result.pay_items if i.item_id.startswith("tfr")] == [
            expected_tfr[expected]
        ]
