"""Tests for the payments of one tax year, drawn from its competence years.

The short plans are a Commercio 4th-level impiegato employed from 1 January to
28 February 2026.  The first pay table of ``universita-tecnologi-aran`` starts
on 25 February 2026, after the 1st of January and of February, so those two
months are not computed.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.assurance.policies import EngineMode
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.employment.inputs import Employment, Permanent
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.family.inputs import (
    DependentRelationship,
    FamilyComposition,
)
from italian_payroll_engine.inputs import CurrentYearTaxFacts
from italian_payroll_engine.period.inputs import PeriodFacts
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.year.competence.inputs import CompetenceYearPlan
from italian_payroll_engine.year.tax_year.inputs import TaxYearPlan
from italian_payroll_engine.year.tax_year.services import calculate_tax_year
from tests.integration.italian_payroll_engine.family.builders import (
    declared_dependent,
)
from tests.integration.italian_payroll_engine.year.builders import (
    NextYearRepository,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.irpef.other_income.builders import (
    employment_only,
)

if TYPE_CHECKING:
    from italian_payroll_engine.year.results import TaxYearResult

_REPO = NextYearRepository()
_EMPLOYER = EmployerProfile(headcount=Headcount(50))
_LATE: dict[int | str, date] = {12: date(2027, 1, 13)}
_SPOUSE = FamilyComposition(
    dependents=(declared_dependent(relationship=DependentRelationship.SPOUSE),)
)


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


def test_the_result_says_what_was_paid_and_how() -> None:
    """Two months of 2026: their payments, on the zero state, as asked."""
    result = _calculate(TaxYearPlan(2026, (_short(),)), mode=EngineMode.OPERATIONAL)

    assert result.tax_year == 2026
    assert result.mode is EngineMode.OPERATIONAL
    assert result.bundle_version == "bundle-7"
    assert result.opening_state == PeriodState.zero()
    assert result.uncovered_runs == ()
    assert [p.run_id.month for p in result.payments[:2]] == [1, 2]
    assert [r.payment_date for r in result.period_results] == [
        p.payment_date for p in result.payments
    ]
    assert result.closing_state.cash.payments == result.payments
    assert all(
        (r.mode, r.bundle_version) == (EngineMode.OPERATIONAL, "bundle-7")
        for r in result.period_results
    )


def test_a_year_already_paid_returns_its_state_and_payments() -> None:
    """Resumed on its own closing state there is nothing left to compute."""
    first = _calculate(TaxYearPlan(2026, (_short(),)))

    again = _calculate(
        TaxYearPlan(2026, (_short(),), opening_state=first.closing_state)
    )

    assert again.period_results == ()
    assert again.opening_state == first.closing_state
    assert again.closing_state == first.closing_state
    assert again.payments == first.payments


def test_a_tax_year_no_plan_pays_in_is_refused() -> None:
    """The 2026 plan pays nothing in 2028."""
    with pytest.raises(
        InvalidInputError,
        match=r"no run of the competence years \[2026\] is paid in tax year 2028",
    ) as raised:
        _calculate(TaxYearPlan(2028, (_short(),)))

    assert (raised.value.field, raised.value.feature) == ("TaxYearPlan", "tax_year")


def test_an_opening_state_of_another_tax_year_is_refused() -> None:
    """The state 2026 closed on cannot open the payments of 2027."""
    closing = _calculate(TaxYearPlan(2026, (_short(),))).closing_state

    with pytest.raises(InvalidInputError) as raised:
        _calculate(TaxYearPlan(2027, (_short(),), opening_state=closing))

    assert raised.value.field == "TaxYearPlan.opening_state"


def test_months_paid_out_of_competence_order_are_refused() -> None:
    """February paid before January would close January after it."""
    plan = _short({1: date(2026, 3, 10), 2: date(2026, 2, 27)})

    with pytest.raises(InvalidInputError, match="competence order") as raised:
        _calculate(TaxYearPlan(2026, (plan,)))

    assert raised.value.field == "TaxYearPlan.competence_years"


def test_the_runs_without_a_pay_table_are_listed_in_their_tax_year_only() -> None:
    """January and February 2026 are of tax year 2026, not of 2027."""
    plan = _plan(dates=dict(_LATE), ccnl="universita-tecnologi-aran", level="TECNOLOGO")
    repo = BundledKnowledgeRepository()

    first = calculate_tax_year(
        TaxYearPlan(2026, (plan,)), repo=repo, resolver=bundled_policies()
    )
    second = calculate_tax_year(
        TaxYearPlan(2027, (plan,)), repo=repo, resolver=bundled_policies()
    )

    assert [u.payment.competence for u in first.uncovered_runs] == [
        date(2026, 1, 1),
        date(2026, 2, 1),
    ]
    assert second.uncovered_runs == ()


def test_the_current_year_facts_of_the_plan_reach_its_payments() -> None:
    """December 2026 paid in 2027 reads the 2027 facts of the tax year."""
    plan = TaxYearPlan(
        2027,
        (_plan(dates=dict(_LATE), family=_SPOUSE),),
        current_year=employment_only(2027),
    )

    (december,) = _calculate(plan).period_results

    (decision,) = [d for d in december.decisions if d.capability == "family_deductions"]
    assert decision.status is CalculationStatus.FINAL


def test_the_ratei_count_the_hours_the_opening_state_records() -> None:
    """Quattordicesima of June 2027: six ratei at 40 hours, six at 20.

    Level 4 in June 2027 has 1,332.46 of minimum, 524.22 of contingenza and
    2.07 of terzo elemento at full time; at 20 hours 666.23, 262.11 and 1.04
    (1.035).  The 2026 ratei weigh twice those of 2027, so the twelve are one
    and a half of the 20-hour month, element by element: 999.35 (999.345),
    393.17 (393.165) and 1.56, together 1,394.08.
    """
    engine = PayrollEngine.bundled()
    full = WeeklyHours(Decimal(40))
    at_40 = replace(commercio_l4(), weekly_hours=full, full_time_weekly_hours=full)
    at_20 = replace(at_40, weekly_hours=WeeklyHours(Decimal(20)))
    state = engine.calculate_competence_year(year(at_40)).next_opening_state
    following = replace(
        year(at_20),
        year=2027,
        current_year=CurrentYearTaxFacts.employment_only(2027, HIRED),
    )

    result = engine.calculate_tax_year(
        TaxYearPlan(2027, (following,), opening_state=state)
    )

    (fourteenth,) = [
        r
        for r in result.period_results
        if r.run is not None and r.run.run_kind is RunKind.FOURTEENTH
    ]
    assert fourteenth.period_gross == Decimal("1394.08")


def test_the_conguaglio_falls_on_the_last_payment_the_plans_make() -> None:
    """The late December is the one payment of 2027 stated: it settles."""
    result = _calculate(TaxYearPlan(2027, (_plan(dates=dict(_LATE)),)))

    assert [p.run_id.month for p in result.payments] == [12]
    assert result.conguaglio == result.payments[-1]
