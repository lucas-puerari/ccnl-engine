"""Payments and closing leave balances produced by the leave run."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.leave import services
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.flexibility.inputs import FlexibilityWeekEvent
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.types import present
from tests.integration.italian_payroll_engine.period.builders import period_request

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_D = Decimal
_ZERO = _D(0)
_LOGISTICA = "logistica-trasporto-confetra"
_STUDI = "studi-professionali-confprofessioni"
_BANK = LeaveBucket.BANCA_ORE
_FLEX = LeaveBucket.FLESSIBILITA
_FERIE = LeaveBucket.FERIE


def _context(request: PeriodCalculationRequest, account: LeaveAccount) -> RunContext:
    opening = request.opening_state
    request = replace(
        request,
        opening_state=replace(opening, accrual=replace(opening.accrual, leave=account)),
    )
    return build_context(request, bundled_repository(), bundled_policies())


def _no_change(year: int) -> Decimal:
    return _ZERO


@pytest.mark.parametrize("regular", [True, False], ids=["regular", "adjustment"])
def test_only_regular_pay_settles_the_bank_at_the_adjusted_monthly_rate(
    *, regular: bool
) -> None:
    """May pays last year's ten hours: (€1,946.84 - €38.79) / 168 * 10."""
    old = LeaveBalance(_BANK, 2025, _D(120), _ZERO)
    current = LeaveBalance(_BANK, 2026, _D(12), _ZERO)
    opening = LeaveAccount((old, current))
    request = period_request(month=5, ccnl=_LOGISTICA, level="3")
    if not regular:
        request = replace(request, run=PayrollRun.adjustment(2026, 5))
    ctx = _context(request, opening)

    result = services._paid(
        ctx, opening, services.leave_terms(ctx), _D("-38.79"), _no_change
    )

    if regular:
        (item,) = present(result.bank).items
        assert (item.quantity, item.amount) == (_D(10), _D("113.57"))
        assert result.account == opening.with_balances(replace(old, settled=True))
    else:
        assert result.bank is None
        assert result.account == opening


def test_a_bank_of_the_overtime_hour_pays_it() -> None:
    """Poste: ten hours of August, 1,957.42 x 14 / 12 / 156 x 1.15, in December."""
    lot = LeaveBalance(
        _BANK, 2026, _D(120), _ZERO, premium_twelfths=_D(18), accrual_month=8
    )
    opening = LeaveAccount((lot,))
    request = period_request(month=12, ccnl="poste-italiane-k700", level="C")
    ctx = _context(request, opening)

    settlement = present(
        services._bank_payout(ctx, opening, services.leave_terms(ctx), _ZERO)
    )

    assert [i.amount for i in settlement.items] == [_D("168.35")]


def test_conditional_bank_pays_only_hours_prevented_by_service() -> None:
    """Research art. 49: of three hours, two pay €17.50 each; one stays."""
    old = LeaveBalance(_BANK, 2025, _D(36), _ZERO)
    opening = LeaveAccount((old,))
    request = period_request(month=3, ccnl="enti-ricerca-aran", level="IV")
    request = replace(
        request,
        employer=replace(
            request.employer,
            bank_service_lapsed_hours=_D(2),
            bank_overtime_hourly_amount=_D("17.50"),
        ),
    )
    ctx = _context(request, opening)

    settlement = present(
        services._bank_payout(ctx, opening, services.leave_terms(ctx), _ZERO)
    )

    (item,) = settlement.items
    assert (item.quantity, item.amount) == (_D(2), _D(35))
    assert settlement.account.balance(_BANK, 2025).residual == _D(1)


@pytest.mark.parametrize(
    ("month", "due"), [(2, False), (3, True)], ids=["before-deadline", "at-deadline"]
)
def test_flexibility_pay_follows_the_employers_programme_start(
    month: int, *, due: bool
) -> None:
    """October 2024 starts it; six months after September 2025 is March 2026."""
    balance = LeaveBalance(_FLEX, 2024, _D(24), _ZERO)
    opening = LeaveAccount((balance,))
    request = period_request(month=month, ccnl=_STUDI, level="4")
    request = replace(
        request, employer=replace(request.employer, flexibility_programme_month=10)
    )
    ctx = _context(request, opening)

    result = services._paid(ctx, opening, services.leave_terms(ctx), _ZERO, _no_change)

    if due:
        (item,) = present(result.flexibility).items
        # Two hours at €1,595.42 / 170 plus the 15% premium, rounded to cents.
        assert (item.quantity, item.amount) == (_D(2), _D("21.59"))
        assert result.account == opening.with_balances(replace(balance, settled=True))
    else:
        assert result.flexibility is None
        assert result.account == opening


def test_flexible_week_credits_the_programme_that_started_last_year() -> None:
    """A 42-hour week earns half an hour in the October 2025 programme."""
    week = FlexibilityWeekEvent(date(2026, 3, 2), _D(42))
    request = period_request(month=3, ccnl=_STUDI, level="4", events=(week,))
    request = replace(
        request, employer=replace(request.employer, flexibility_programme_month=10)
    )
    ctx = _context(request, LeaveAccount())

    result = services.run_leave(ctx, _ZERO, _no_change)

    assert result.account.balance(_FLEX, 2025) == LeaveBalance(
        _FLEX, 2025, _D(6), _ZERO
    )


@pytest.mark.parametrize("known", [True, False], ids=["known-hours", "unknown-hours"])
def test_leave_taken_at_half_time_uses_or_asks_for_accrual_hours(
    *, known: bool
) -> None:
    """A day from full time pays the missing half of €1,946.84 / 22."""
    event = LeaveTakenEvent(date(2026, 11, 6), _FERIE, _D(1))
    request = replace(
        period_request(
            month=11, ccnl=_LOGISTICA, level="3", weekly_hours=20, events=(event,)
        ),
        full_time_weekly_hours=WeeklyHours(_D(40)),
    )
    balance = LeaveBalance(
        _FERIE, 2025, _D(12), _ZERO, hours_lots=((_D(12), _D(1)),) if known else None
    )
    ctx = _context(request, LeaveAccount((balance,)))

    result = services.run_leave(ctx, _ZERO, _no_change)

    assert result.account.balance(_FERIE, 2025).taken == _D(1)
    issues = [i.code for i in result.issues if i.code == "leave_hours_unstated"]
    if known:
        (item,) = present(result.hours).items
        assert item.amount == _D("44.25")
        assert issues == []
    else:
        assert result.hours is None
        assert issues == ["leave_hours_unstated"]


def test_regular_run_credits_the_mandatory_abi_reduction() -> None:
    """One served month in 2026 earns one twelfth of 15.5 annual hours."""
    ctx = _context(
        period_request(month=3, ccnl="bancari-abi", level="3A1"), LeaveAccount()
    )

    result = services.run_leave(ctx, _ZERO, _no_change)

    assert result.account.balance(
        LeaveBucket.WORKING_TIME_REDUCTION, 2026
    ).accrued_twelfths == _D("15.5")


def test_regular_run_reports_an_incomplete_sickness_history() -> None:
    """ABI cannot count whole sick months before the recorded history."""
    opening = PeriodState.zero()
    opening = replace(
        opening, accrual=replace(opening.accrual, sickness_known_from=date(2026, 2, 1))
    )
    request = period_request(month=3, ccnl="bancari-abi", level="3A1", opening=opening)
    ctx = _context(request, LeaveAccount())

    result = services.run_leave(ctx, _ZERO, _no_change)

    (notice,) = [i for i in result.issues if i.code == "leave_sickness_history_unknown"]
    assert not notice.blocks
