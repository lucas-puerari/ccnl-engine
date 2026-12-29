"""SMI signed 2022 PDF p. 176: photogravure new-hire annual award.

Level 2 receives EUR 863.88 annually, hence EUR 863.88 / 12 times
20%, 40%, 60%, 100% = EUR 14.40, 28.80, 43.19, 71.99 a month.
Months 19-24 are not printed: keep the worker's 40% instalment.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("hired", "expected"),
    [
        (date(2025, 10, 1), []),
        (date(2025, 9, 1), [Decimal("14.40")]),
        (date(2025, 3, 1), [Decimal("28.80")]),
        (date(2024, 9, 1), [Decimal("28.80")]),
        (date(2024, 3, 1), [Decimal("43.19")]),
        (date(2023, 9, 1), [Decimal("71.99")]),
    ],
)
def test_photogravure_new_hire_progression(
    hired: date, expected: list[Decimal]
) -> None:
    """The hire had no photogravure award with the previous employer."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="2",
        roles=frozenset({"photogravure_award_new_hire"}),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        item.amount.quantize(Decimal("0.01"))
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and "PHOTO_AWARD_" in item.item_id
    ] == expected


@pytest.mark.parametrize(
    ("level", "annual", "expected"),
    [
        ("1", "779.31", "64.94"),
        ("2", "863.88", "71.99"),
        ("3", "917.37", "76.45"),
        ("4", "1016.69", "84.72"),
        ("5", "1164.72", "97.06"),
        ("6", "1329.29", "110.77"),
    ],
)
def test_photogravure_full_award_by_level(
    level: str, annual: str, expected: str
) -> None:
    """Verify all six annual sums on page 176 at full seniority."""
    # Point 9, T 176: each annual sum / 12 at month 31+;
    # level 1: 779.31 / 12 = 64.9425 -> 64.94;
    # level 2: 863.88 / 12 = 71.99;
    # level 3: 917.37 / 12 = 76.4475 -> 76.45, not 1016.69 / 12 = 84.72.
    # Level 4: 1016.69 / 12 = 84.724166... -> 84.72, not 110.77.
    # Level 5: 1164.72 / 12 = 97.06; level 6: 1329.29 / 12 = 110.77.
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code=level,
        roles=frozenset({"photogravure_award_new_hire"}),
        seniority=SeniorityFact.since(
            date(2022, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert (Decimal(annual) / 12).quantize(Decimal("0.01")) == Decimal(expected)
    assert [
        item.amount.quantize(Decimal("0.01"))
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning" and "PHOTO_AWARD_" in item.item_id
    ] == [Decimal(expected)]


@pytest.mark.parametrize(
    ("level", "annual", "expected"),
    [
        ("1", "779.31", "64.94"),
        ("2", "863.88", "71.99"),
        ("3", "917.37", "76.45"),
        ("4", "1016.69", "84.72"),
        ("5", "1164.72", "97.06"),
        ("6", "1329.29", "110.77"),
    ],
)
def test_photogravure_previous_award_paid_on_hiring(
    level: str, annual: str, expected: str
) -> None:
    """The hire already awarded by the previous employer gets the full band."""
    # Point 9, T 176: hiring with the award skips all new-hire tiers:
    # L1 EUR 779.31 / 12 = EUR 64.94; L2 EUR 863.88 / 12 = EUR 71.99;
    # L3 EUR 917.37 / 12 = EUR 76.45 immediately, not EUR 0;
    # L4 EUR 1016.69 / 12 = EUR 84.72; L5 EUR 1164.72 / 12
    # = EUR 97.06; L6 EUR 1329.29 / 12 = EUR 110.77.
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code=level,
        roles=frozenset({"photogravure_award_previous_hire"}),
        seniority=SeniorityFact.since(
            date(2026, 3, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert (Decimal(annual) / 12).quantize(Decimal("0.01")) == Decimal(expected)
    assert [
        item.amount.quantize(Decimal("0.01"))
        for item in result.pay_items
        if item.kind == "fixed_allowance_earning"
        and "PHOTO_AWARD_PREVIOUS" in item.item_id
    ] == [Decimal(expected)]
