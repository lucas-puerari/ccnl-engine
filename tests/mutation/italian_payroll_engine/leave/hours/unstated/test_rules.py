"""The notice of leave paid without the hours it matured at."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.hours.unstated.rules import hours_notice
from italian_payroll_engine.leave.types import LeaveBucket

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_FERIE = LeaveBucket.FERIE
_D = Decimal


def _stretch(day: int, weekly: int | None) -> MonthSegment:
    hours = None if weekly is None else WeeklyHours(_D(weekly))
    return MonthSegment(date(2026, 11, day), "3", hours)


def _request(
    weekly: int = 40,
    segments: tuple[MonthSegment, ...] = (),
    ratei: tuple[str | None, str, str] | None = None,
) -> PeriodCalculationRequest:
    windows: tuple[SimpleNamespace, ...] = ()
    if ratei is not None:
        weighted, matured, unweighted = ratei
        windows = (
            SimpleNamespace(
                weighted=None if weighted is None else _D(weighted),
                matured=_D(matured),
                unweighted=_D(unweighted),
            ),
        )
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            weekly_hours=WeeklyHours(_D(weekly)),
            full_time_weekly_hours=WeeklyHours(_D(40)),
            month_segments=segments,
            opening_state=SimpleNamespace(
                accrual=SimpleNamespace(extra_month_windows=windows)
            ),
        ),
    )


def _account(
    bucket: LeaveBucket = _FERIE, held: Decimal | None = None, accrued: int = 120
) -> LeaveAccount:
    return LeaveAccount((
        LeaveBalance(bucket, 2025, _D(accrued), _D(0), hours_twelfths=held),
    ))


def test_the_notice_names_the_balances_paid() -> None:
    """Two years left at the end; the hours of a third are stated."""
    account = _account().with_balances(
        LeaveBalance(LeaveBucket.GIORNATE_PERMESSO, 2026, _D(12), _D(0)),
        LeaveBalance(_FERIE, 2026, _D(12), _D(0), hours_twelfths=_D(6)),
    )
    (notice,) = hours_notice(_request(20), account, account.settled())

    assert notice.code == "leave_hours_unstated"
    assert notice.message == (
        "the balance of ferie 2025, giornate_permesso 2026 does not say at which "
        "hours its days matured: they are worth the pay in force; state "
        "LeaveBalance.hours_twelfths if the hours were others"
    )
    assert notice.status is CalculationStatus.PROVISIONAL
    assert notice.cause is IssueCause.CONDITION
    assert notice.capability == "leave"
    assert notice.blocks is False


@pytest.mark.parametrize(
    ("request_", "told"),
    [
        (_request(), False),
        (_request(20), True),
        (_request(segments=(_stretch(1, 20), _stretch(16, None))), True),
        (_request(segments=(_stretch(1, 40), _stretch(16, None))), False),
        (_request(ratei=("3", "4", "0")), True),
        (_request(ratei=("3", "4", "1")), False),
        (_request(ratei=("4", "4", "0")), False),
        (_request(ratei=(None, "4", "0")), False),
    ],
)
def test_only_where_the_hours_can_matter(
    request_: PeriodCalculationRequest, *, told: bool
) -> None:
    """Part time, a part-time stretch and not a new level, or ratei at fewer hours."""
    account = _account()

    assert bool(hours_notice(request_, account, account.settled())) is told


def test_only_for_days_the_run_pays() -> None:
    """Taken or settled; not a bucket in hours, stated hours or no days."""
    part_time, account = _request(20), _account()

    assert hours_notice(part_time, account, account.taken(_FERIE, 2025, _D(1)))
    assert hours_notice(part_time, account, account) == ()
    settled = account.settled()
    assert hours_notice(part_time, settled, settled) == ()
    for other in (
        _account(LeaveBucket.ROL),
        _account(held=_D(60)),
        _account(accrued=0),
    ):
        assert hours_notice(part_time, other, other.settled()) == ()
    overdrawn = LeaveAccount((replace(account.balances[0], taken_twelfths=_D(130)),))
    assert hours_notice(part_time, overdrawn, overdrawn.settled()) == ()
