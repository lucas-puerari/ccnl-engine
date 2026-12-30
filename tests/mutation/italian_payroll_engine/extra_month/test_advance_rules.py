"""Direct checks of calendar-year advances and their signed true-up."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.calendar.services import advance_schedules
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.payment_day.rules import service_pay_date
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.advance.rules import (
    advance_adjustment,
    advance_difference,
)
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.services import (
    _after_payment,
    _keep_window,
)
from italian_payroll_engine.extra_month.qualification.services import settlement_years
from italian_payroll_engine.extra_month.schedule.models import (
    ExtraMonthKind,
    ExtraMonthSchedule,
)
from italian_payroll_engine.extra_month.schedule.rules import settlement_payment_date
from italian_payroll_engine.extra_month.settlement.run import with_advance_adjustment
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.inputs import EmploymentPeriod, PeriodState
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_D = Decimal
_JAN = date(2026, 1, 1)
_JUNE = date(2026, 6, 30)
_JULY = date(2026, 7, 1)
_DEC = date(2026, 12, 31)
_KIND = ExtraMonthKind.FOURTEENTH
_ADVANCE = ExtraMonthSchedule(_KIND, "fourteenth", 6, 1)
_ROLLING = ExtraMonthSchedule(_KIND, "fourteenth", 6, 7)
_ID = "funivie-anef"
_PAID = (_D(12), _D("2022.32"), _D("2022.32"))
_ZERO = (_D(0), _D(0))


def _context(run: PayrollRun, *, advances: bool = True) -> RunContext:
    worker = commercio_l4(EmploymentPeriod(_JAN))
    if advances:
        worker = replace(worker, ccnl_id=_ID, category=None)
    request = replace(period(worker, run.month), run=run).calculation_request()
    return build_context(request, bundled_repository(), bundled_policies())


def _opening(ctx: RunContext, window: ExtraMonthWindow) -> RunContext:
    state = PeriodState.zero()
    opening = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    return replace(ctx, request=replace(ctx.request, opening_state=opening))


def test_calendar_year_window_and_rolling_window_have_different_payment_years() -> None:
    """The July rateo still belongs to this advance but to next year's rolling pay."""
    assert _ADVANCE.advances
    assert not _ROLLING.advances
    assert _ADVANCE.accrual_window(2026).end == _DEC
    assert _ROLLING.accrual_window(2026).end == _JUNE
    assert _ADVANCE.payment_year_for(_JULY) == 2026
    assert _ROLLING.payment_year_for(_JUNE) == 2026
    assert _ROLLING.payment_year_for(_JULY) == 2027


def test_termination_settlement_years_do_not_create_a_new_advance_window() -> None:
    """A July departure settles no second window after the advance was paid."""
    assert settlement_years(_ADVANCE, _JULY, _JUNE) == ()
    assert settlement_years(_ADVANCE, _JUNE, _JULY) == (2026,)
    assert settlement_years(_ADVANCE, date(2026, 5, 31), _JUNE) == (2026,)
    assert settlement_years(_ROLLING, _JULY, _JUNE) == (2027,)
    assert settlement_years(_ROLLING, _JULY, date(2026, 7, 20)) == (2026, 2027)
    assert settlement_years(_ROLLING, _JUNE, _JUNE) == ()


def test_settlement_date_can_require_service_to_month_end() -> None:
    """An early ordinary payday does not change the contractual exit cutoff."""
    funivie = load_ccnl(_ID)
    early = date(2026, 6, 28)
    assert settlement_payment_date(funivie, "fourteenth", 6, early) == _JUNE
    assert settlement_payment_date(funivie, "fourteenth", 6, _JULY) == _JULY
    assert settlement_payment_date(funivie, "fourteenth", 12, _DEC) == _DEC
    assert settlement_payment_date(funivie, "thirteenth", 6, early) == early
    assert (
        settlement_payment_date(load_ccnl("federcasa"), "fourteenth", 6, early) == early
    )
    assert (
        settlement_payment_date(
            load_ccnl("metalmeccanico-federmeccanica"), "fourteenth", 6, early
        )
        == early
    )


def test_advance_schedule_and_service_date_respect_hire_cutoff() -> None:
    """No June advance for a June hire under the Funivie May cutoff."""
    ccnl = load_ccnl(_ID)
    late = EmploymentPeriod(date(2026, 6, 1))
    assert advance_schedules(ccnl, 2026, _JUNE, None)[0].payment_month == 6
    assert advance_schedules(ccnl, 2026, _JUNE, EmploymentPeriod(date(2026, 5, 31)))
    assert not advance_schedules(ccnl, 2026, _JUNE, late)
    assert service_pay_date(_JAN, ccnl, late) == late.started_on
    assert service_pay_date(_JUNE, ccnl, late) == _JUNE
    assert service_pay_date(_JAN, ccnl, None) == _JAN
    other = load_ccnl("commercio-confcommercio")
    assert not advance_schedules(other, 2026, _JUNE, late)
    assert service_pay_date(_JAN, other, late) == _JAN
    no_clause = load_ccnl("metalmeccanico-federmeccanica")
    assert not advance_schedules(no_clause, 2026, _JUNE, late)
    assert service_pay_date(_JAN, no_clause, late) == _JAN


def test_advance_cannot_be_requested_at_the_other_pay_month() -> None:
    """An eligible June hire cohort cannot request the late-hire December run."""
    with pytest.raises(InvalidInputError, match="payable in month 6"):
        _context(PayrollRun.fourteenth(2026, 12))


def test_advance_requires_a_calendar_year_and_a_valid_cutoff() -> None:
    """A December payment, non-January start or impossible date is invalid."""
    clause = load_ccnl(_ID).parameters.fourteenth_accrual
    assert clause is not None
    for changes in (
        {"advance_payment_month": 12},
        {"first_month": 7},
        {"late_hire_cutoff": (2, 30)},
    ):
        with pytest.raises(ValidationError):
            type(clause).model_validate(clause.model_dump() | changes)


def test_advance_keeps_the_accrual_window_and_the_actual_payment_apart() -> None:
    """June payment does not mature another six twelfths in the closing state."""
    ctx = _context(PayrollRun.fourteenth(2026, 6))
    (empty,) = _after_payment(ctx, ())
    assert empty.matured == 0
    assert empty.advance == _PAID
    five = replace(empty, matured=_D(5), weighted=_D(5), advance=None)
    (held,) = _after_payment(ctx, (five,))
    assert held.matured == 5
    assert held.advance == _PAID
    assert _keep_window(held, _JULY, {(_KIND.value, 2026)})
    assert not _keep_window(held, _DEC, {(_KIND.value, 2026)})
    assert _keep_window(five, _JULY, set())
    assert not _keep_window(five, _JULY, {(_KIND.value, 2026)})
    assert not _after_payment(replace(ctx, accrual=None), (five,))
    rolling = _context(PayrollRun.fourteenth(2026, 6), advances=False)
    assert not _after_payment(rolling, (five,))


def test_advance_difference_uses_original_pay_for_recovery_only() -> None:
    """Recovery uses the paid average (168.53); the added twelfth rounds to 168.52."""
    ctx = _context(PayrollRun.regular(2026, 12))
    assert advance_difference(ctx, _KIND.value, _D(1), _D(12), _PAID) == _ZERO
    assert advance_difference(ctx, _KIND.value, _D(1), _D(11), _PAID) == (
        _D("-168.53"),
        _D("-168.53"),
    )
    assert advance_difference(
        ctx, _KIND.value, _D(1), _D(12), (_D(11), _D(0), _D(0))
    ) == (_D("168.52"), _D("168.52"))


def test_advance_adjustment_posts_once_at_window_close() -> None:
    """Only a closing run posts the excess twelfths, with signed bases."""
    initial = ExtraMonthSettlement()
    december = _context(PayrollRun.regular(2026, 12))
    assert advance_adjustment(december) == _ZERO
    assert with_advance_adjustment(initial, december) is initial
    held = ExtraMonthWindow(
        _KIND,
        2026,
        date(2026, 11, 30),
        _D(10),
        weighted=_D(10),
        days_known=False,
        advance=_PAID,
    )
    december = _opening(december, held)
    assert advance_adjustment(december) == (_D("-168.53"), _D("-168.53"))
    settled = with_advance_adjustment(initial, december)
    assert settled.items[0].amount == settled.entries[0].amount == _D("-168.53")
    assert settled.inps_base == settled.irpef_base == settled.tfr_base == _D("-168.53")
    july = _opening(_context(PayrollRun.regular(2026, 7)), held)
    assert advance_adjustment(july) == _ZERO
    extra = _opening(_context(PayrollRun.fourteenth(2026, 6)), held)
    assert advance_adjustment(extra) == _ZERO
    assert (
        advance_adjustment(
            replace(december, request=replace(december.request, run=None))
        )
        == _ZERO
    )
    rolling = _opening(_context(PayrollRun.regular(2026, 12), advances=False), held)
    assert advance_adjustment(rolling) == _ZERO
