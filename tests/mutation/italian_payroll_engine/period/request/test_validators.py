"""A request the employment does not hold is refused, naming what to change."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.period.request.validators import check_employment_fit
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.mutation.italian_payroll_engine.refusals import assert_refused


def _check(**changes: Any) -> None:  # noqa: ANN401
    values: dict[str, Any] = {
        "employer": EmployerProfile(headcount=Headcount(50)),
        "period_id": PeriodId(year=2026, month=3),
        "payment_date": date(2026, 3, 28),
        "ccnl_id": "commercio-terziario-confcommercio",
        "level_code": "4",
        "run": PayrollRun.regular(2026, 3),
        "employment_period": EmploymentPeriod(date(2026, 1, 1)),
    }
    check_employment_fit(PeriodCalculationRequest(**(values | changes)))


def test_a_regular_month_outside_the_employment_is_refused() -> None:
    """The message gives the month and the span of the employment."""
    assert_refused(
        lambda: _check(
            employment_period=EmploymentPeriod(date(2026, 4, 1), date(2026, 4, 30))
        ),
        "regular run 2026-03 is outside the employment (2026-04-01 to 2026-04-30)",
        None,
        "employment_facts",
    )


def test_imported_windows_over_the_employment_are_all_listed() -> None:
    """Four ratei of each extra month in the three months from January."""
    windows = tuple(
        ExtraMonthWindow(
            kind=kind,
            payment_year=2026,
            through=date(2026, 3, 31),
            matured=Decimal(4),
            days_known=False,
        )
        for kind in (ExtraMonthKind.THIRTEENTH, ExtraMonthKind.FOURTEENTH)
    )
    zero = PeriodState.zero()
    state = replace(zero, accrual=replace(zero.accrual, extra_month_windows=windows))
    reason = (
        "2026: 4 ratei through 2026-03-31, more than the 3 month(s) of the "
        "employment from 2026-01-01"
    )

    assert_refused(
        lambda: _check(opening_state=state),
        f"thirteenth {reason}; fourteenth {reason}",
        "OpeningBalances.extra_month_windows",
        "opening_balances",
    )
