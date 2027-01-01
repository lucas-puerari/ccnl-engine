"""Construction checks of PeriodCalculationRequest: types and employment."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.period.request.validators import (
    check_employment_fit,
    employment_gap,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.refusals import assert_refused

_YEAR = 2026


def _request(**kwargs: Any) -> PeriodCalculationRequest:  # noqa: ANN401
    fields: dict[str, Any] = {
        "period_id": PeriodId(year=_YEAR, month=3),
        "payment_date": date(_YEAR, 3, 27),
        "ccnl_id": "metalmeccanico-federmeccanica",
        "level_code": "C3",
        "employer": EmployerProfile(headcount=Headcount(50)),
    }
    fields.update(kwargs)
    return PeriodCalculationRequest(**fields)


class TestFieldTypes:
    """Values of the wrong type raise InvalidInputError at construction."""

    @pytest.mark.parametrize(
        ("field", "value"),
        [
            ("weekly_hours", 40),
            ("full_time_weekly_hours", 40),
            ("contributable_hours", 120),
            ("seniority", 24),
            ("period_id", (2026, 3)),
            ("payment_date", "2026-03-27"),
            ("ccnl_id", 7),
            ("contract_type", "permanent"),
            ("employer", 50),
            ("contribution_history", date(1996, 1, 1)),
            ("events", None),
            ("employment_period", date(_YEAR, 1, 1)),
            ("opening_state", None),
        ],
    )
    def test_raw_value_is_invalid_input(self, field: str, value: object) -> None:
        """A raw value where a typed one is expected is a domain error."""
        with pytest.raises(
            InvalidInputError, match=rf"^PeriodCalculationRequest\.{field} must be"
        ) as raised:
            _request(**{field: value})
        assert raised.value.field == f"PeriodCalculationRequest.{field}"

    def test_typed_values_are_accepted(self) -> None:
        """Value objects of the declared types construct the request."""
        request = _request(
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        )
        assert request.weekly_hours == WeeklyHours(Decimal(20))


class TestRegularRunInEmployment:
    """A regular run must fall in a month with a day of employment."""

    def test_run_before_hire_is_invalid_input(self) -> None:
        """A regular run of a month before the hire date is rejected."""
        employment = EmploymentPeriod(started_on=date(_YEAR, 4, 1))
        with pytest.raises(InvalidInputError, match="outside the employment"):
            _request(employment_period=employment)

    def test_run_after_termination_is_invalid_input(self) -> None:
        """A regular run of a month after the termination is rejected."""
        employment = EmploymentPeriod(date(_YEAR, 1, 1), date(_YEAR, 2, 28))
        with pytest.raises(InvalidInputError, match="outside the employment"):
            _request(employment_period=employment)

    def test_partial_month_is_accepted(self) -> None:
        """A hire in the run month leaves the run inside the employment."""
        employment = EmploymentPeriod(started_on=date(_YEAR, 3, 20))
        assert _request(employment_period=employment).employment_period == employment

    def test_extra_month_run_is_not_bound(self) -> None:
        """An extra-month run is not checked against the employment months."""
        employment = EmploymentPeriod(started_on=date(_YEAR, 4, 1))
        run = PayrollRun.thirteenth(_YEAR, 3)
        assert employment_gap(PeriodId(year=_YEAR, month=3), run, employment) is None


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
