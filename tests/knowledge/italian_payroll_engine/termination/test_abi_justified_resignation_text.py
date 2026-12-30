"""Signed art. 88(4-5), coordinated PDF p. 217."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.knowledge.italian_payroll_engine.termination.builders import decision

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("bancari-abi")


def _resign(hire_day: int, retirement: bool | None) -> PeriodResult:
    ended = date(2026, 3, 15)
    return commercio_run(
        NoticeIndemnityEvent(ended, retirement_conditions_met=retirement),
        TerminationTFREvent(
            ended, amount=Decimal(0), separate_tax_rate=Decimal("0.23")
        ),
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2016, 3, hire_day), ended, TerminationCause.RESIGNATION, True
        ),
    )


def _amounts(result: PeriodResult, kind: str) -> list[Decimal]:
    """Select pay items by kind.

    Returns:
        Their amounts, in the order posted.
    """
    return [item.amount for item in result.pay_items if item.kind == kind]


@pytest.mark.parametrize(
    ("hire_day", "expected"),
    [(15, "11365.68"), (14, "17048.52")],
    ids=["up-to-ten-years", "over-ten-years"],
)
def test_justified_worker_resignation_adds_the_signed_months(
    hire_day: int, expected: str
) -> None:
    """Art. 88(4): monthly EUR 2,742.34 + 2 x 49.54 = EUR 2,841.42.

    This is in addition to the substitute employer notice. Include the
    additional monthly payments in separate tax, but not in notice INPS.
    """
    result = _resign(hire_day, False)
    assert _amounts(result, "resignation_indemnity_item") == [Decimal(expected)]
    (notice,) = _amounts(result, "notice_indemnity_item")
    tax = decision(result, "taxed_at_tfr_rate")
    assert tax.inputs["indemnity"] == notice + Decimal(expected)
    assert tax.inputs["rate"] == Decimal("0.23")


def test_retirement_conditions_take_priority() -> None:
    """Art. 88(5): the retirement award replaces the just-cause treatment."""
    result = _resign(15, True)
    assert not _amounts(result, "resignation_indemnity_item")
    assert _amounts(result, "notice_indemnity_item") == [Decimal("9234.62")]
    missing = _resign(15, None)
    stated = _resign(15, False)
    for kind in ("resignation_indemnity_item", "notice_indemnity_item"):
        assert _amounts(missing, kind) == _amounts(stated, kind) != []
    assert any(i.fact == "retirement_conditions_met" for i in missing.issues)
