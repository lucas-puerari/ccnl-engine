"""Notices of ferie paid without its accrual ratio after a stated change."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.hours.unstated.rules import (
    _hours_matter,
    hours_notice,
)
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FERIE = LeaveBucket.FERIE
_D = Decimal


def _request(first: int = 20, last: int = 20) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            full_time_weekly_hours=WeeklyHours(_D(40)),
            month_segments=(
                MonthSegment(date(2026, 11, 1), "3", WeeklyHours(_D(first))),
                MonthSegment(date(2026, 11, 16), "3", WeeklyHours(_D(last))),
            ),
        ),
    )


@pytest.mark.parametrize(
    ("first", "last", "weight", "expected"),
    [
        (20, 20, None, True),
        (20, 40, None, True),
        (40, 40, 3, True),
        (40, 40, 4, False),
        (40, 40, None, False),
    ],
)
def test_main_part_time_evidence(
    first: int, last: int, weight: int | None, *, expected: bool
) -> None:
    """Use current hours, earlier stretches or the weighted extra-month accrual."""
    request = cast("SimpleNamespace", _request(first, last))
    request.weekly_hours = WeeklyHours(_D(last))
    request.opening_state = SimpleNamespace(
        accrual=SimpleNamespace(
            extra_month_windows=(
                SimpleNamespace(
                    weighted=None if weight is None else _D(weight),
                    matured=_D(5),
                    unweighted=_D(1),
                ),
            )
        )
    )
    assert _hours_matter(cast("PeriodCalculationRequest", request)) is expected


def test_the_notice_names_the_affected_years() -> None:
    """Report unknown ferie but not known ferie or other buckets."""
    account = LeaveAccount().with_balances(
        LeaveBalance(_FERIE, 2024, _D(12), _D(0)),
        LeaveBalance(_FERIE, 2025, _D(12), _D(0), hours_twelfths=_D(6)),
        LeaveBalance(_FERIE, 2026, _D(12), _D(0)),
        LeaveBalance(LeaveBucket.GIORNATE_PERMESSO, 2026, _D(12), _D(0)),
    )
    (notice,) = hours_notice(_request(40, 20), account, account.settled())
    assert notice.code == "leave_hours_unstated"
    assert notice.message == (
        "ferie 2024, 2026 paid without its accrual working time; "
        "state LeaveBalance.hours_lots for the days at other hours"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.capability == "leave"
    assert notice.blocks is False


@pytest.mark.parametrize("stated", [False, True])
def test_part_time_alone_does_not_assert_a_change(*, stated: bool) -> None:
    """A caller can explicitly flag an imported balance with incomplete history."""
    balance = LeaveBalance(_FERIE, 2025, _D(12), _D(0), hours_changed=stated)
    account = LeaveAccount((balance,))
    assert bool(hours_notice(_request(), account, account.settled())) is stated


def test_only_unknown_days_taken_raise_the_notice() -> None:
    """Known days are taken first; the unlabelled remainder uses current pay."""
    balance = LeaveBalance(
        _FERIE, 2026, _D(24), _D(0), hours_lots=((_D(12), _D(1)),), hours_changed=True
    )
    account = LeaveAccount((balance,))
    after_one = account.taken(_FERIE, 2026, _D(1))
    assert hours_notice(_request(), account, account) == ()
    assert hours_notice(_request(), account, after_one) == ()
    assert hours_notice(_request(), after_one, after_one.taken(_FERIE, 2026, _D(1)))
