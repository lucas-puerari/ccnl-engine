"""The national schedule of ABI Appendix 4 on the hourly parental leave.

Level 3A1, 2742.34 EUR a month, hourly divisor 204.92: an hour of leave
withholds 13.3825 EUR. A day of leave is 7.5 hours, 8 for complementary work.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    ParentalLeaveTaken,
)
from tests.mutation.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)

_UNKNOWN = "parental_hourly_agreement_unknown"


def _leave(average: str, *hours: str) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(
            LeaveHours(date(2026, 3, day), Decimal(value))
            for day, value in enumerate(hours, start=2)
        ),
        date(2025, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(average),
        protection_ended_on=date(2025, 9, 1),
    )


def test_complementary_role_makes_a_day_of_eight_hours() -> None:
    """Two four-hour periods: 8 x 2742.34 / 204.92 = 107.06."""
    result = _run(
        _leave("8", "4", "4"),
        ccnl_id="bancari-abi",
        level_code="3A1",
        roles=frozenset({"complementary_activity"}),
    )
    assert _amounts(result)["absence_deduction"][1] == Decimal("107.06")


def test_period_of_exactly_one_hour_is_accepted() -> None:
    """One hour and six and a half: 7.5 x 2742.34 / 204.92 = 100.37."""
    result = _run(_leave("7.5", "1", "6.5"), ccnl_id="bancari-abi", level_code="3A1")
    assert _amounts(result)["absence_deduction"][1] == Decimal("100.37")


def test_period_under_one_hour_is_refused() -> None:
    """Half an hour and seven are a whole day, but one period is too short."""
    with pytest.raises(InvalidInputError) as raised:
        _run(_leave("7.5", "0.5", "7"), ccnl_id="bancari-abi", level_code="3A1")
    assert "the CCNL requires at least 1 hour(s) of leave per day" in str(raised.value)
    assert raised.value.field == "HourlyParentalLeaveEvent.hours"


@pytest.mark.parametrize(
    ("ccnl_id", "level", "average", "asked"),
    [
        pytest.param("bancari-abi", "3A1", "7.5", False, id="national"),
        pytest.param("metalmeccanico-federmeccanica", "C3", "8", True, id="local"),
    ],
)
def test_local_agreement_is_asked_only_without_a_national_schedule(
    ccnl_id: str, level: str, average: str, asked: bool
) -> None:
    """The national hours need no local agreement; the others do."""
    half = str(Decimal(average) / 2)
    result = _run(_leave(average, half, half), ccnl_id=ccnl_id, level_code=level)
    assert (_UNKNOWN in {issue.code for issue in result.issues}) is asked


def test_stated_local_agreement_is_reported() -> None:
    """A local agreement the caller states is still outside the national hours."""
    leave = replace(_leave("7.5", "3.75", "3.75"), local_hourly_agreement=True)
    result = _run(leave, ccnl_id="bancari-abi", level_code="3A1")
    codes = {issue.code for issue in result.issues}
    assert "parental_hourly_agreement_unmodelled" in codes
