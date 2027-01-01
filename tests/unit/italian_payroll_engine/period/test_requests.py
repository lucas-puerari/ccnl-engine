"""The INPS base of other employments a request states in its opening state."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours, WorkPattern
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.irpef.other_income.inputs import (
    CurrentYearTaxFacts,
    IncomeEstimateQuality,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId

_IMPORTED = PeriodState(
    accrual=EmploymentAccrualState(
        inps_bases=(InpsBaseYtd(2026, Decimal(9000), Decimal(4000)),)
    )
)


def _facts(tax_year: int, inps_base: str) -> CurrentYearTaxFacts:
    return CurrentYearTaxFacts(
        tax_year=tax_year,
        other_employment_income=Decimal(5000),
        other_employment_inps_base=Decimal(inps_base),
        other_income=Decimal(0),
        main_dwelling_income=Decimal(0),
        exempt_regime_income=Decimal(0),
        estimated_on=date(tax_year, 3, 1),
        quality=IncomeEstimateQuality.CERTIFIED,
    )


def _request(
    current_year: CurrentYearTaxFacts | None, payment_date: date = date(2026, 6, 27)
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=6),
        payment_date=payment_date,
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
        opening_state=_IMPORTED,
        current_year=current_year,
    )


def test_the_declaration_of_the_competence_year_replaces_the_carried_base() -> None:
    """The latest declaration of the year wins; this employment's base stays."""
    request = _request(_facts(2026, "6500.00"))

    assert request.opening_state.accrual.inps_base(2026) == InpsBaseYtd(
        2026, Decimal(9000), Decimal("6500.00")
    )


def test_a_declaration_of_another_year_leaves_the_state() -> None:
    """Facts of 2027 do not state the base of the 2026 competence year."""
    request = _request(_facts(2027, "6500.00"), payment_date=date(2027, 1, 12))

    assert request.opening_state is _IMPORTED


def test_no_declaration_leaves_the_state() -> None:
    """Without current-year facts the base carried in the state counts."""
    assert _request(None).opening_state is _IMPORTED


@pytest.mark.parametrize(
    "changes",
    [
        {"full_time_week_days": 3},
        {"regione": "bad"},
        {"comune_belfiore": "bad"},
        {"work_province": "bad"},
        {
            "level_started_on": date(2026, 1, 1),
            "employment_period": EmploymentPeriod(started_on=date(2026, 2, 1)),
        },
        {
            "weekly_hours": WeeklyHours(Decimal(30)),
            "work_pattern": WorkPattern(
                weekday_hours=(Decimal(8),) * 5 + (Decimal(0),) * 2
            ),
        },
    ],
)
def test_invalid_request_facts_are_rejected(changes: dict[str, Any]) -> None:
    """The request checks dates, hours and jurisdiction codes together."""
    with pytest.raises(InvalidInputError):
        replace(_request(None), **changes)


@pytest.mark.parametrize(
    "changes", [{"level_code": 1}, {"hourly_pay_elements": Decimal(-1)}]
)
def test_invalid_request_field_identifies_feature(changes: dict[str, Any]) -> None:
    """Type and amount errors identify the period request feature."""
    with pytest.raises(InvalidInputError) as error:
        replace(_request(None), **changes)
    assert error.value.feature == "period_request"
