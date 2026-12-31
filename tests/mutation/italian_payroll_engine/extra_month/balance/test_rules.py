"""The ratei a recorded window leaves to pay, and the weight they carry."""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.balance.rules import (
    reconciled_scale,
    window_matured,
    with_weighted_balance,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule

_MAY = tuple(date(2026, 5, 1) + timedelta(days=i) for i in range(31))


def _accrual(*, absent: bool = False) -> ExtraMonthAccrual:
    """Hired 1 July 2025: the ratei of the June 2026 quattordicesima.

    Returns:
        Twelve ratei, eleven with May not accruing.
    """
    return ExtraMonthAccrual.of(
        run_schedule(ExtraMonthKind.FOURTEENTH, 6, Decimal(1)),
        2026,
        EmploymentPeriod(date(2025, 7, 1)),
        non_accruing_days=frozenset(_MAY) if absent else frozenset(),
    )


def _window(**changes: object) -> ExtraMonthWindow:
    fields: dict[str, object] = {
        "kind": ExtraMonthKind.FOURTEENTH,
        "payment_year": 2026,
        "through": date(2026, 3, 31),
        "matured": Decimal(8),
        "days_known": False,
    }
    return ExtraMonthWindow(**{**fields, **changes})  # type: ignore[arg-type]


def test_an_import_replaces_the_months_to_its_day() -> None:
    """Eight of the nine months to March: eleven ratei; a known window: 12."""
    assert window_matured(_accrual(), (_window(),)) == 11
    assert window_matured(_accrual(), (_window(days_known=True),)) == 12
    assert window_matured(_accrual(), (_window(payment_year=2027),)) == 12
    assert window_matured(_accrual(), ()) == 12
    early = _window(through=date(2025, 6, 30), matured=Decimal(0))
    assert window_matured(_accrual(), (early,)) == 12


def test_a_month_suspended_after_the_import_counts_once() -> None:
    """May suspended after the import of March: eleven ratei counted, ten due."""
    window = _window(
        through=date(2026, 6, 30), matured=Decimal(10), non_accruing_days=_MAY
    )
    accrual = _accrual(absent=True)
    assert accrual.accrued == 11
    assert window_matured(accrual, (window,)) == 10


def test_never_below_zero() -> None:
    """An import of no rateo on a window of none counted."""
    window = _window(matured=Decimal(0), through=date(2026, 6, 30))
    assert window_matured(_accrual(), (window,)) == 0


def test_a_weighted_scale_is_brought_to_the_reconciled_ratei() -> None:
    """A weight of 11 over 12 counted is one over the 11 reconciled."""
    scale = Decimal(11) / Decimal(12)
    assert reconciled_scale(scale, _accrual(), (_window(),)) == 1
    assert reconciled_scale(scale, _accrual(), ()) == scale
    nothing = _window(matured=Decimal(0), through=date(2026, 6, 30))
    assert reconciled_scale(scale, _accrual(), (nothing,)) == scale


def test_the_balance_reconciles_only_a_weighted_scale() -> None:
    """A state with the window's weight: 11 ratei at one; else the scale stays."""
    scale = Decimal(11) / Decimal(12)
    accrual = replace(_accrual(), scale=scale)
    window = (_window(liquidated=Decimal(2), weighted=Decimal(8)),)
    zero = PeriodState.zero()
    history = PeriodState(
        accrual=EmploymentAccrualState(extra_month_windows=window), cash=zero.cash
    )

    weighted = with_weighted_balance(accrual, window, history)
    assert (weighted.accrued, weighted.scale) == (Decimal(9), Decimal(1))
    for unweighted in (None, zero):
        plain = with_weighted_balance(accrual, window, unweighted)
        assert (plain.accrued, plain.scale) == (Decimal(9), scale)
