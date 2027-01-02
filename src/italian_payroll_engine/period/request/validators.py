"""Construction checks of a period calculation request.

A regular run outside the employment is described here, so that the
request raises ``InvalidInputError`` at construction instead of a silent
result deep in the calculation.  Field types are checked with
:mod:`italian_payroll_engine.validators`.
"""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.absence.insured.support.inputs import wage_support_errors
from italian_payroll_engine.absence.insured.weather.validators import (
    weather_stop_errors,
)
from italian_payroll_engine.compensation.presence.inputs import (
    validate_duty_days,
    validate_presence_days,
    validate_qualifying_days,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.balance.validators import imported_window_errors
from italian_payroll_engine.period.request.events.validators import (
    event_errors,
    settled_errors,
)
from italian_payroll_engine.period.request.meal.validators import validate_meal_days
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.validators import require_date, require_decimal

if TYPE_CHECKING:
    from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.run.models import PayrollRun
    from italian_payroll_engine.run.types import PeriodId

__all__ = [
    "check_day_counts",
    "check_employment_fit",
    "check_prior_extra_amount",
    "employment_gap",
]


def employment_gap(
    period_id: PeriodId,
    run: PayrollRun | None,
    employment: EmploymentPeriod | None,
) -> str | None:
    """Describe a regular run for a month without a day of employment.

    Args:
        period_id: Competence month of the run.
        run: The run, ``None`` for the regular run of the month.
        employment: Employment period, ``None`` when not tracked.

    Returns:
        A message when the run is regular and ``employment`` has no day in
        its month, otherwise ``None``.
    """
    regular = run is None or run.run_kind is RunKind.REGULAR
    if (
        employment is None
        or not regular
        or employment.overlaps_month(period_id.year, period_id.month)
    ):
        return None
    return (
        f"regular run {period_id.year}-{period_id.month:02d} is outside the "
        f"employment ({employment.started_on} to {employment.ended_on})"
    )


def check_employment_fit(request: PeriodCalculationRequest) -> None:
    """Refuse a request whose run or events the employment does not hold.

    Raises:
        InvalidInputError: When the regular run has no day of employment
            (:func:`employment_gap`), an event does not fit the employment
            (:func:`~italian_payroll_engine.period.request.events.validators.event_errors`),
            states a settlement or a notice a closed run paid
            (:func:`~italian_payroll_engine.period.request.events.validators.settled_errors`)
            or an imported extra-month window holds more than it could
            (:func:`~italian_payroll_engine.extra_month.balance.validators.imported_window_errors`).
    """
    period = request.employment_period
    gap = employment_gap(request.period_id, request.run, period)
    if gap is not None:
        raise InvalidInputError(gap, feature="employment_facts")
    state = request.opening_state
    errors = (
        *event_errors(request.events, period),
        *settled_errors(request.events, state.termination),
        *wage_support_errors(request.events),
        *weather_stop_errors(request.events),
    )
    if errors:
        raise InvalidInputError(
            "; ".join(errors), field="PeriodFacts.events", feature="employment_facts"
        )
    imported = imported_window_errors(
        () if state is None else state.accrual.extra_month_windows, period
    )
    if imported:
        raise InvalidInputError(
            "; ".join(imported),
            field="OpeningBalances.extra_month_windows",
            feature="opening_balances",
        )


def check_prior_extra_amount(amount: Decimal | None) -> None:
    """Reject a negative pre-existing extra-month amount of a direct request.

    ``require_decimal`` raises ``InvalidInputError`` for a value that is not
    a ``Decimal`` of at least zero.
    """
    require_decimal(
        amount,
        "PeriodCalculationRequest.prior_extra_month_amount",
        feature="period_request",
        minimum=Decimal(0),
        optional=True,
    )


def check_day_counts(request: PeriodCalculationRequest) -> None:
    """Validate day counts and dates reported for the run.

    Raises:
        InvalidInputError: When an agile date falls outside the month, a
            day count is out of range, or site days exceed presence days.
    """
    for day in request.agile_work_days:
        require_date(day, "PeriodFacts.agile_work_days", feature="agile_work")
        if (day.year, day.month) != (request.period_id.year, request.period_id.month):
            msg = "agile work dates must belong to the run month"
            raise InvalidInputError(
                msg, field="PeriodFacts.agile_work_days", feature="agile_work"
            )
    validate_presence_days(
        request.presence_days,
        request.site_presence_days,
        owner="PeriodCalculationRequest",
        eligible_days=request.allowance_eligible_days,
    )
    validate_duty_days(request.cash_duty_days, owner="PeriodCalculationRequest")
    validate_qualifying_days(
        request.qualifying_presence_days, owner="PeriodCalculationRequest"
    )
    validate_meal_days(
        request.meal_benefit_days, request.period_id.year, request.period_id.month
    )
    validate_meal_days(
        request.meal_voucher_count,
        request.period_id.year,
        request.period_id.month,
        "meal_voucher_count",
    )
