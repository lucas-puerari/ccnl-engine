"""Art. 43-44, FLAI 2022-2025 PDF pp. 48-49: two distinct wage tables.

At a stated contractual hourly wage of EUR 10, two overtime hours cost
EUR 25.00 (agricultural) or EUR 25.80 (floriculture). Eight ordinary
holiday hours add EUR 28.00 or EUR 32.00; eight ordinary night hours
add EUR 32.00 or EUR 38.40. The ordinary hour is separate from its premium.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.event.facade import (
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")


@pytest.mark.parametrize(
    ("subsector", "overtime", "holiday", "night", "holiday_overtime", "night_holiday"),
    [
        ("agricoli", "25.00", "28.00", "32.00", "28.00", "29.00"),
        ("florovivaisti", "25.80", "32.00", "38.40", "30.00", "31.00"),
    ],
)
def test_hand_computed_hours_by_subsector(
    subsector: str,
    overtime: str,
    holiday: str,
    night: str,
    holiday_overtime: str,
    night_holiday: str,
) -> None:
    """EUR 10/hour: 2h x (1 + overtime premium), 8h x ordinary premium.

    Holiday and night overtime each cost 2h x (1 + the printed premium).
    """
    ccnl, missing = with_subsector(
        load_ccnl("operai-agricoli-florovivaisti"), subsector, WorkerCategory.OPERAIO
    )
    assert not missing
    assert ccnl.work_rules is not None
    supplements = ccnl.work_rules.time_supplements
    assert supplements is not None
    bands = CCNLOvertimeBands.of(ccnl, 2026, "Area1")
    for kind, expected in (
        ("weekday", overtime),
        ("holiday", holiday_overtime),
        ("night_holiday", night_holiday),
    ):
        event = OvertimeEvent(
            date(2026, 3, 10), Decimal(2), Decimal(10), kind=OvertimeKind(kind)
        )
        rate = resolve_overtime_rate(event, bands)
        assert rate.derived
        assert rate.multiplier * event.hours * Decimal(10) == Decimal(expected)
    ordinary = {
        band.work.value: band
        for band in supplements.supplement_bands
        if band.service is None
    }
    shifts = (
        {"night_shift", "night_holiday_shift"}
        if subsector == "agricoli"
        else {"night_shift"}
    )
    assert set(ordinary) == {"holiday", "night", "night_holiday", *shifts}
    for work, expected in (("holiday", holiday), ("night", night)):
        historical = ordinary[work].rate.period_at(date(2022, 6, 1))
        assert historical is not None  # The cited 2022-2025 text starts in 2022.
        premium = ordinary[work].rate.period_at(date(2026, 3, 10))
        assert premium is not None
        assert premium.value is not None
        assert Decimal(8) * Decimal(10) * premium.value == Decimal(expected)


@pytest.mark.parametrize(
    ("day", "month"),
    [
        (date(2022, 12, 31), None),
        (date(2024, 3, 19), Decimal("1421.29")),
        (date(2025, 1, 1), Decimal("1492.27")),
        (date(2026, 6, 1), Decimal("1568.38")),
    ],
)
def test_floriculture_table_by_date(day: date, month: Decimal | None) -> None:
    """Area 1: 8.41, 8.83 (accord of 2023) and 9.28033 (2026) an hour, x 169."""
    level = load_ccnl("operai-agricoli-florovivaisti").level_by_code("Area1")
    period = level.base_salary_by_subsector["florovivaisti"].period_at(day)

    assert (None if period is None else period.value) == month
