"""What scales the ratei, in the inputs of their decision."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.decision.services import _weight_inputs
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.extra_month.services import run_schedule

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_NONE = {
    "state_through": "none",
    "state_matured": "none",
    "state_liquidated": "none",
    "state_weighted": "none",
    "state_days_known": "none",
}


def _accrual(kind: ExtraMonthKind = ExtraMonthKind.THIRTEENTH) -> ExtraMonthAccrual:
    month = 12 if kind is ExtraMonthKind.THIRTEENTH else 6
    accrual = ExtraMonthAccrual.of(
        run_schedule(kind, month, Decimal(1)), 2026, EmploymentPeriod(date(2026, 1, 1))
    )
    return replace(accrual, scale=Decimal("1.25"))


def _ctx(
    windows: tuple[ExtraMonthWindow, ...] = (),
    hours: Decimal | None = Decimal(20),
    full: Decimal | None = Decimal(40),
) -> RunContext:
    state = PeriodState(
        accrual=EmploymentAccrualState(extra_month_windows=windows),
        cash=PeriodState.zero().cash,
    )
    request = SimpleNamespace(
        weekly_hours=None if hours is None else WeeklyHours(hours),
        full_time_weekly_hours=None if full is None else WeeklyHours(full),
        opening_state=state,
    )
    return cast("RunContext", SimpleNamespace(request=request))


def _window(**changes: object) -> ExtraMonthWindow:
    fields: dict[str, object] = {
        "kind": ExtraMonthKind.THIRTEENTH,
        "payment_year": 2026,
        "through": date(2026, 11, 30),
        "matured": Decimal(11),
        "liquidated": Decimal(2),
        "weighted": Decimal("6.5"),
    }
    return ExtraMonthWindow(**{**fields, **changes})  # type: ignore[arg-type]


def test_the_window_of_the_extra_month_and_its_year() -> None:
    """Every field of the window, with the scale and the run's ratio."""
    others = (
        _window(kind=ExtraMonthKind.FOURTEENTH, matured=Decimal(3), weighted=None),
        _window(payment_year=2027, through=date(2026, 12, 31), matured=Decimal(7)),
    )
    inputs = _weight_inputs(_ctx((*others, _window())), _accrual())
    assert inputs == {
        "scale": Decimal("1.25"),
        "hours_ratio": Decimal("0.5"),
        "state_through": "2026-11-30",
        "state_matured": Decimal(11),
        "state_liquidated": Decimal(2),
        "state_weighted": Decimal("6.5"),
        "state_days_known": "true",
    }


def test_a_window_without_weight_or_days() -> None:
    """An import: no weight and days not known."""
    window = _window(weighted=None, days_known=False)
    inputs = _weight_inputs(_ctx((window,)), _accrual())
    assert (inputs["state_weighted"], inputs["state_days_known"]) == ("none", "false")


@pytest.mark.parametrize(
    ("hours", "full"), [(None, Decimal(40)), (Decimal(20), None), (None, None)]
)
def test_no_window_and_no_hours(hours: Decimal | None, full: Decimal | None) -> None:
    """Without hours the ratio is not stated; without a window every field is none."""
    other = _window(kind=ExtraMonthKind.FOURTEENTH)
    inputs = _weight_inputs(_ctx((other,), hours, full), _accrual())
    assert inputs == {"scale": Decimal("1.25"), "hours_ratio": "none", **_NONE}
