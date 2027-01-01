"""The true-up of an advance: when it posts and what it is worth."""

from __future__ import annotations

from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.extra_month.advance.rules import (
    advance_adjustment,
    advance_difference,
)
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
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
_KIND = ExtraMonthKind.FOURTEENTH


@dataclass
class _Chain:
    """A monthly pay of 1000 base, 200 seniority, 100 allowances, 60 TFR-free."""

    fraction: Decimal = Decimal(1)

    def for_extra_month(self, _months: int) -> _Chain:
        return self

    def scaled(self, fraction: Decimal) -> _Chain:
        return _Chain(fraction)

    @property
    def base(self) -> Decimal:
        return 1000 * self.fraction

    @property
    def seniority(self) -> Decimal:
        return 200 * self.fraction

    @property
    def allowances_total(self) -> Decimal:
        return 100 * self.fraction

    @property
    def tfr_excluded_total(self) -> Decimal:
        return 60 * self.fraction


def _priced(
    due: str, paid: tuple[str, str, str], fraction: str = "1"
) -> tuple[Decimal, Decimal]:
    request = SimpleNamespace(weekly_hours=None, full_time_weekly_hours=None)
    ctx = SimpleNamespace(request=request, ratei_chain=_Chain())
    advance = (_D(paid[0]), _D(paid[1]), _D(paid[2]))
    return advance_difference(
        cast("RunContext", ctx), _KIND.value, _D(fraction), _D(due), advance
    )


def test_less_than_one_twelfth_more_is_paid_at_the_closing_pay() -> None:
    """Half a twelfth of 1300 is 54.17, of which 2.50 outside the TFR."""
    assert _priced("12.5", ("12", "1200", "1200")) == (_D("54.17"), _D("51.67"))


def test_the_excess_of_a_half_fourteenth_is_half_a_twelfth() -> None:
    """Two twelfths of half a fourteenth: 2 x 0.5 / 12 of 1300 and of 60."""
    assert _priced("12", ("10", "1200", "1200"), "0.5") == (
        _D("108.33"),
        _D("103.33"),
    )


def test_a_recovery_takes_back_the_average_paid_of_each_twelfth() -> None:
    """Two of 10 twelfths paid 1000 and 900 come back: 200 and 180."""
    assert _priced("8", ("10", "1000", "900")) == (_D("-200.00"), _D("-180.00"))


def _closing(
    run: PayrollRun,
    window: ExtraMonthWindow,
    ended_on: date | None = None,
    *,
    half_time: bool = False,
) -> tuple[Decimal, Decimal]:
    worker = replace(
        commercio_l4(EmploymentPeriod(date(2026, 1, 1), ended_on)),
        ccnl_id="funivie-anef",
        category=None,
    )
    request = replace(period(worker, run.month), run=run).calculation_request()
    ctx = build_context(request, bundled_repository(), bundled_policies())
    state = PeriodState.zero()
    opening = replace(
        state, accrual=replace(state.accrual, extra_month_windows=(window,))
    )
    changed = replace(ctx.request, opening_state=opening)
    if half_time:
        changed = replace(
            changed,
            weekly_hours=WeeklyHours(_D(20)),
            full_time_weekly_hours=WeeklyHours(_D(40)),
        )
    return advance_adjustment(replace(ctx, request=changed))


def _held(
    matured: str,
    weighted: str,
    paid: tuple[str, str, str],
    unweighted: str = "0",
    through: date = date(2026, 8, 31),
) -> ExtraMonthWindow:
    return ExtraMonthWindow(
        _KIND,
        2026,
        through,
        _D(matured),
        weighted=_D(weighted),
        unweighted=_D(unweighted),
        advance=(_D(paid[0]), _D(paid[1]), _D(paid[2])),
    )


def test_the_month_the_employment_ends_settles_the_advance() -> None:
    """Ended 30 September: 9 twelfths due of 12 paid, a quarter comes back."""
    window = _held("8", "8", ("12", "1200", "1200"))
    ended = date(2026, 9, 30)
    assert _closing(PayrollRun.regular(2026, 9), window, ended) == (
        _D("-300.00"),
        _D("-300.00"),
    )


def test_ratei_of_unknown_weight_are_due_at_the_hours_of_the_run() -> None:
    """Half time: weight 3 plus December 0.5 plus 2 x 0.5 is 4.5 of 9 paid."""
    window = _held("11", "3", ("9", "900", "900"), "2", through=date(2026, 11, 30))
    run = PayrollRun.regular(2026, 12)
    assert _closing(run, window, half_time=True) == (_D("-450.00"), _D("-450.00"))


def test_twelfths_beyond_the_advance_are_paid() -> None:
    """11 recorded and December: one more than the 11 paid, 168.52."""
    window = _held("11", "11", ("11", "0", "0"), through=date(2026, 11, 30))
    assert _closing(PayrollRun.regular(2026, 12), window) == (
        _D("168.52"),
        _D("168.52"),
    )
