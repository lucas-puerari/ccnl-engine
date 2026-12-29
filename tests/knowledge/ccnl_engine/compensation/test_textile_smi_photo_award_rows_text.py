"""SMI signed 2022 PDF p. 176: photogravure new-hire annual award.

Level 2 receives EUR 863.88 annually, hence EUR 863.88 / 12 times
20%, 40%, 60%, 100% = EUR 14.40, 28.80, 43.19, 71.99 a month.
Months 19-24 are not printed: keep the worker's 40% instalment.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine import Employment
from ccnl_engine.inputs import NoPensionFund, Permanent, SeniorityFact, SenioritySource
from tests.knowledge.ccnl_engine.severance.builders import no_tfr_fund
from tests.knowledge.ccnl_engine.support import regular_period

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
