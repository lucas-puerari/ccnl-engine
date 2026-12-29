"""Competence-year INPS declarations survive cash-year tax facts."""

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.irpef.other_income.inputs import CurrentYearTaxFacts
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.competence.services import calculate_competence_year
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.integration.italian_payroll_engine.year.builders import NextYearRepository

_REPO = NextYearRepository()


def _facts(year: int, base: str) -> CurrentYearTaxFacts:
    return replace(
        CurrentYearTaxFacts.employment_only(year, date(year, 1, 1)),
        other_employment_inps_base=Decimal(base),
    )


@pytest.mark.parametrize("day", [12, 13])
@pytest.mark.parametrize("preexisting", [False, True])
def test_cash_facts_do_not_replace_competence_inps(day: int, preexisting: bool) -> None:
    """Both annual APIs retain the updated base across the IVS ceiling."""
    opening = PeriodState.zero() if preexisting else None
    plan = CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id="commercio-confcommercio",
            level_code="4",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        payment_dates={12: date(2027, 1, day)},
        current_year=_facts(2026, "120000"),
        opening_state=opening,
    )
    competence = calculate_competence_year(
        plan, repo=_REPO, resolver=bundled_policies()
    )
    tax = calculate_tax_year(
        TaxYearPlan(
            tax_year=2026 if day == 12 else 2027,
            competence_years=(replace(plan, opening_state=None),),
            opening_state=opening,
            current_year=_facts(
                2026 if day == 12 else 2027, "120000" if day == 12 else "0"
            ),
        ),
        repo=_REPO,
        resolver=bundled_policies(),
    )
    for result in (competence, tax):
        base = result.closing_state.accrual.inps_base(2026)
        assert base.other_employers == Decimal(120000)
        assert result.period_results
