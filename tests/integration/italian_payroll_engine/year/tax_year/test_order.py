"""Annual payment dates must preserve competence closure order."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.inputs import PeriodInput
from italian_payroll_engine.period.services import bundled_policies, calculate_period
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.integration.italian_payroll_engine.year.builders import NextYearRepository

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.year.results import CompetenceYearResult, TaxYearResult

_REPO = NextYearRepository()
_RESOLVER = bundled_policies()


def _plan(year: int = 2026, dates: dict[int, date] | None = None) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=year,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(year, 1, 1), date(year, 2, 28))
            if year == 2026
            else EmploymentPeriod(date(2026, 1, 1), date(year, 2, 28)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        payment_dates=dates or {},
    )


def _calculate(
    plan: CompetenceYearPlan, api: str, opening: PeriodState | None = None
) -> CompetenceYearResult | TaxYearResult:
    if api == "competence":
        return calculate_competence_year(
            replace(plan, opening_state=opening), repo=_REPO, resolver=_RESOLVER
        )
    return calculate_tax_year(
        TaxYearPlan(plan.year, (plan,), opening_state=opening),
        repo=_REPO,
        resolver=_RESOLVER,
    )


@pytest.mark.parametrize("api", ["competence", "tax"])
def test_reversed_dates_rejected_before_first_calculation(api: str) -> None:
    """An invalid February payment must not allow January to close first."""
    plan = _plan(dates={1: date(2026, 3, 10), 2: date(2026, 2, 28)})
    with pytest.raises(InvalidInputError, match="competence order"):
        _calculate(plan, api)


@pytest.mark.parametrize("api", ["competence", "tax"])
def test_same_payment_date_keeps_competence_order(api: str) -> None:
    """Ties are resolved by run order, not by input mapping order."""
    plan = _plan(dates={1: date(2026, 2, 28), 2: date(2026, 2, 28)})
    result = _calculate(plan, api)
    assert [r.period_id.month for r in result.period_results] == [1, 2]


def test_cross_year_payments_reject_reverse_competence() -> None:
    """The tax-year API rejects a late prior-year payment after January."""
    previous = _plan(dates={2: date(2027, 1, 13)})
    following = _plan(2027, dates={1: date(2027, 1, 10)})
    with pytest.raises(InvalidInputError, match="competence order"):
        calculate_tax_year(
            TaxYearPlan(2027, (previous, following)),
            repo=_REPO,
            resolver=_RESOLVER,
        )


def test_cross_year_dates_rejected_in_competence_plan() -> None:
    """An earlier competence month cannot be paid in the next tax year last."""
    plan = _plan(dates={1: date(2027, 1, 14)})
    with pytest.raises(InvalidInputError, match="competence order"):
        _calculate(plan, "competence")


@pytest.mark.parametrize("api", ["competence", "tax"])
def test_resumed_plan_rejects_earlier_month(api: str) -> None:
    """The opening state is considered before any pending payment is computed."""
    plan = _plan()
    february = calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 2),
            payment_date=date(2026, 2, 28),
            employment=plan.employment,
            employer=plan.employer,
        ).calculation_request(),
        repo=_REPO,
        resolver=_RESOLVER,
    )
    with pytest.raises(InvalidInputError, match="competence order"):
        _calculate(plan, api, february.closing_state)
