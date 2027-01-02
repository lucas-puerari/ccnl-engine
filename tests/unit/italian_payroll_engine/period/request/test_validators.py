"""Construction checks of PeriodCalculationRequest: types and employment."""

from __future__ import annotations

import re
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
from italian_payroll_engine.working_time.inputs import OvertimeEvent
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


def test_formal_agile_dates_must_be_in_the_competence_month() -> None:
    """The date boundaries are inclusive within March, not the next month."""
    days = (date(_YEAR, 3, 1), date(_YEAR, 3, 31))
    assert _request(agile_work_days=days).agile_work_days == days
    for day in (date(_YEAR, 2, 28), date(_YEAR, 4, 1), date(_YEAR + 1, 3, 1)):
        with pytest.raises(InvalidInputError, match="agile work dates must belong"):
            _request(agile_work_days=(*days, day))


@pytest.mark.parametrize(
    ("inputs", "field", "feature", "reason"),
    [
        *(
            pytest.param(
                {field: value},
                f"PeriodCalculationRequest.{field}",
                "period_request",
                f"PeriodCalculationRequest.{field} must be",
                id=f"{field}-type",
            )
            for field, value in {
                "weekly_hours": 40,
                "full_time_weekly_hours": 40,
                "contributable_hours": 120,
                "seniority": 24,
                "period_id": (2026, 3),
                "payment_date": "2026-03-27",
                "ccnl_id": 7,
                "contract_type": "permanent",
                "employer": 50,
                "contribution_history": date(1996, 1, 1),
                "events": None,
                "employment_period": date(_YEAR, 1, 1),
                "opening_state": None,
            }.items()
        ),
        pytest.param(
            {"presence_days": -1},
            "PeriodCalculationRequest.presence_days",
            "period_facts",
            "PeriodCalculationRequest.presence_days must be between 0 and 31",
            id="negative-presence",
        ),
        pytest.param(
            {"presence_days": 2, "site_presence_days": 3},
            "PeriodCalculationRequest.site_presence_days",
            "period_facts",
            "PeriodCalculationRequest.site_presence_days cannot exceed presence_days",
            id="site-presence-exceeds-total",
        ),
        pytest.param(
            {"allowance_eligible_days": 32},
            "PeriodCalculationRequest.allowance_eligible_days",
            "period_facts",
            "PeriodCalculationRequest.allowance_eligible_days must be between 0 and 31",
            id="allowance-days-above-31",
        ),
        pytest.param(
            {"cash_duty_days": ((Decimal(2), Decimal(1)),)},
            "PeriodCalculationRequest.cash_duty_days",
            "presence_allowances",
            "PeriodCalculationRequest.cash_duty_days must contain at most 31 "
            "valid daily durations",
            id="cash-duty-exceeds-scheduled-hours",
        ),
        pytest.param(
            {"qualifying_presence_days": {"MEAL": Decimal(32)}},
            "PeriodCalculationRequest.qualifying_presence_days.MEAL",
            "presence_allowances",
            "PeriodCalculationRequest.qualifying_presence_days.MEAL must be",
            id="qualifying-days-above-31",
        ),
        pytest.param(
            {"agile_work_days": ("2026-03-10",)},
            "PeriodFacts.agile_work_days",
            "agile_work",
            "PeriodFacts.agile_work_days must be a date",
            id="agile-day-type",
        ),
        pytest.param(
            {"agile_work_days": (date(_YEAR, 4, 1),)},
            "PeriodFacts.agile_work_days",
            "agile_work",
            "agile work dates must belong to the run month",
            id="agile-day-of-another-month",
        ),
        pytest.param(
            {
                "period_id": PeriodId(year=_YEAR, month=2),
                "payment_date": date(_YEAR, 2, 27),
                "meal_voucher_count": 29,
            },
            "PeriodCalculationRequest.meal_voucher_count",
            "period_request",
            "PeriodCalculationRequest.meal_voucher_count must be an int >= 0 and <= 28",
            id="vouchers-exceed-february-days",
        ),
        pytest.param(
            {"prior_extra_month_amount": Decimal("-0.01")},
            "PeriodCalculationRequest.prior_extra_month_amount",
            "period_request",
            "PeriodCalculationRequest.prior_extra_month_amount must be a finite "
            "Decimal >= 0",
            id="negative-prior-extra-amount",
        ),
        pytest.param(
            {
                "employment_period": EmploymentPeriod(date(_YEAR, 3, 10)),
                "events": (OvertimeEvent(date(_YEAR, 3, 9), Decimal(1)),),
            },
            "PeriodFacts.events",
            "employment_facts",
            "OvertimeEvent of 2026-03-09 is outside the employment",
            id="overtime-before-hire-in-competence-month",
        ),
        pytest.param(
            {
                "employment_period": EmploymentPeriod(date(_YEAR, 3, 10)),
                "events": tuple(
                    OvertimeEvent(date(_YEAR, 3, day), Decimal(1)) for day in (8, 9)
                ),
            },
            "PeriodFacts.events",
            "employment_facts",
            "OvertimeEvent of 2026-03-08 is outside the employment "
            "(2026-03-10 to None): no work is owed on that day; "
            "OvertimeEvent of 2026-03-09 is outside the employment",
            id="every-event-before-hire-is-listed",
        ),
    ],
)
def test_invalid_request_identifies_the_rejected_input(
    inputs: dict[str, object], field: str, feature: str, reason: str
) -> None:
    """Construction rejects the invalid fact and identifies its field and feature."""
    with pytest.raises(InvalidInputError, match=f"^{re.escape(reason)}") as raised:
        _request(**inputs)
    assert raised.value.field == field
    assert raised.value.feature == feature


def test_typed_values_are_accepted() -> None:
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
