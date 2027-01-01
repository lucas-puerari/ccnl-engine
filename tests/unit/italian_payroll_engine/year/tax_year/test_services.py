"""Tests for the payments of one tax year, drawn from its competence years.

The short plans are a Commercio 4th-level impiegato employed from 1 January to
28 February 2026.  The first pay table of ``universita-tecnologi-aran`` starts
on 25 February 2026, after the 1st of January and of February, so those two
months are not computed.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.inputs import PeriodFacts
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.integration.italian_payroll_engine.year.builders import (
    NextYearRepository,
)
from tests.knowledge.italian_payroll_engine.balance.builders import unpaid_months_before
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)

if TYPE_CHECKING:
    from italian_payroll_engine.family.inputs import (
        FamilyComposition,
    )
    from italian_payroll_engine.year.results import TaxYearResult

_REPO = NextYearRepository()
_EMPLOYER = EmployerProfile(headcount=Headcount(50))


def _plan(
    period: EmploymentPeriod | None = None,
    *,
    dates: dict[int | str, date] | None = None,
    family: FamilyComposition | None = None,
    ccnl: str = "commercio-confcommercio",
    level: str = "4",
) -> CompetenceYearPlan:
    return CompetenceYearPlan(
        year=2026,
        employment=Employment(
            ccnl_id=ccnl,
            level_code=level,
            employment_period=period,
            contract_type=Permanent(),
        ),
        employer=_EMPLOYER,
        payment_dates=dates or {},
        default_facts=PeriodFacts(family_composition=family),
        current_year=None if family is None else employment_only(2026),
    )


def _short(dates: dict[int | str, date] | None = None) -> CompetenceYearPlan:
    return _plan(EmploymentPeriod(date(2026, 1, 1), date(2026, 2, 28)), dates=dates)


def _calculate(
    plan: TaxYearPlan, mode: EngineMode = EngineMode.SIMULATION
) -> TaxYearResult:
    return calculate_tax_year(
        plan,
        repo=_REPO,
        resolver=bundled_policies(),
        bundle_version="bundle-7",
        mode=mode,
    )


def test_a_tax_year_no_plan_pays_in_is_refused() -> None:
    """The 2026 plan pays nothing in 2028."""
    with pytest.raises(
        InvalidInputError,
        match=r"no run of the competence years \[2026\] is paid in tax year 2028",
    ) as raised:
        _calculate(TaxYearPlan(2028, (_short(),)))

    assert (raised.value.field, raised.value.feature) == ("TaxYearPlan", "tax_year")


def test_months_paid_out_of_competence_order_are_refused() -> None:
    """February paid before January would close January after it."""
    plan = _short({1: date(2026, 3, 10), 2: date(2026, 2, 27)})

    with pytest.raises(InvalidInputError, match="competence order") as raised:
        _calculate(TaxYearPlan(2026, (plan,)))

    assert raised.value.field == "TaxYearPlan.competence_years"


def test_resumed_tax_year_preserves_closed_payments_without_computing_them() -> None:
    """The tax year's payment list includes both closed runs, but it assesses none."""
    opening = unpaid_months_before(3, day=28)
    plan = TaxYearPlan(2026, (_short(),), opening_state=opening)
    result = _calculate(plan, EngineMode.OPERATIONAL)
    assert tuple(str(payment.run_id) for payment in result.payments) == (
        "2026-01-regular",
        "2026-02-regular",
    )
    assert result.coverage.closed == result.payments
    assert result.period_results == ()
    assert result.closing_state == opening
    assert result.bundle_version == "bundle-7"
    assert result.mode is EngineMode.OPERATIONAL
