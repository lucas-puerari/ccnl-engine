"""The hours of a month paid by the hour, their notices and their pay."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.proration.month.results import CountedHours
from italian_payroll_engine.compensation.proration.month.rules import worker_week
from italian_payroll_engine.decision.models import CalculationStatus

_D = Decimal


def _allowance(code: str, *, tfr: bool = True) -> Allowance:
    return Allowance.model_construct(  # type: ignore[call-arg]
        code=code, in_kind=False, tfr_relevant=tfr, months_per_year=None
    )


_CHAIN = MonthlyPayChain(
    base=_D("1342.34"),
    seniority=_D("27.68"),
    allowances=(
        (_allowance("waste"), _D("15.00")),
        (_allowance("other", tfr=False), _D("17.30")),
    ),
)


def _basis(hours: int = 160, **more: object) -> CountedHours:
    return CountedHours(
        _D(hours),
        _D(173),
        _D(8),
        week=worker_week(None, _D(48), more.pop("days", None), 6),  # type: ignore[arg-type]
        holiday_day=_D(8),
        **more,  # type: ignore[arg-type]
    )


def test_the_hours_and_the_day() -> None:
    """A holiday of 8 hours is 1/21.625 of the month."""
    basis = _basis(calendar=_D(160))

    assert (basis.paid_hours, basis.counted_hours) == (_D(168), _D(168))
    assert basis.day_divisor == _D("21.625")
    assert basis.of_week == dict.fromkeys(range(5), _D("9.6"))


def test_fewer_hours_than_the_calendar_are_not_counted() -> None:
    """Why they are fewer is not known."""
    assert _basis(calendar=_D("160.01")).counted_hours is None


@pytest.mark.parametrize(
    ("days", "told"), [(None, "5 days, not stated"), (6, "6 days")]
)
def test_the_notice_of_the_hours_counted(days: int | None, told: str) -> None:
    """It says the week and names the fact that takes its place."""
    issue = _basis(days=days).issue()

    assert issue is not None
    assert (issue.code, issue.capability) == ("hourly_pay_hours_counted", "base_salary")
    assert issue.message == (
        "the CCNL pays the worker by the hour: 160.00 hours are counted from the "
        f"calendar, on a week of 48.00 hours over {told}, less the holidays and the "
        "absences of the run; the ferie and the paid permits are in them; state "
        "PeriodFacts.ordinary_hours_worked for other hours"
    )
    assert issue.status is CalculationStatus.PROVISIONAL
    assert (issue.fact, issue.blocks) == ("ordinary_hours_worked", False)


def test_the_notice_of_a_leave_in_stated_hours() -> None:
    """Only with a leave in the run."""
    assert _basis(stated=True).issue() is None
    issue = _basis(stated=True, leave=True).issue()

    assert issue is not None
    assert issue.code == "hourly_pay_leave_in_stated_hours"
    assert issue.blocks is False


def test_the_pay_of_the_hours() -> None:
    """168 of 173 hours: the base at 7.759, a task whole for the whole month.

    1,303.51; 27.68 x 168 / 173 = 26.88; 17.30 x 168 / 173 = 16.80.
    """
    basis = _basis(whole=_D(168), monthly=frozenset({"waste"}), base_places=3)

    paid = basis.priced_on(_D("1342.34"), _D(173)).apply(_CHAIN)

    assert (paid.base, paid.seniority) == (_D("1303.51"), _D("26.88"))
    assert [v for _, v in paid.allowances] == [_D("15.00"), _D("16.80")]


@pytest.mark.parametrize(("whole", "task"), [(336, "7.50"), (100, "15.00")])
def test_a_task_in_part_of_a_month(whole: int, task: str) -> None:
    """In proportion to the hours of the whole month, never more than whole."""
    basis = _basis(whole=_D(whole), monthly=frozenset({"waste"}))

    assert basis.apply(_CHAIN).allowances[0][1] == _D(task)


def test_an_hour_the_ccnl_does_not_print() -> None:
    """The exact quotient: 1,342.34 x 168 / 173 = 1,303.54."""
    basis = _basis()

    assert basis.priced_on(_D("1342.34"), _D(173)) is basis
    assert basis.apply(_CHAIN).base == _D("1303.54")


def test_the_pay_the_tfr_keeps() -> None:
    """16 hours: 124.15 and 2.56, 1.39 of a task, without the 1.60 left out."""
    basis = _basis(kept=_D(16))

    assert basis.pay_kept_in_tfr(_CHAIN) == _D("128.10")
