"""Direct boundary checks for the split leave and bank clauses."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.rules import _entry_pay_problem
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.fund.health.yearly.rules import _enrolment_share
from italian_payroll_engine.leave.accrual.ferie.hire.rules import hire_year_credit
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import (
    _abolished_credit,
    _unknown_extra_hours,
)
from italian_payroll_engine.leave.handlers import (
    LeaveTerms,
    _bucket_modelled,
    _check_minimum_taken,
)
from italian_payroll_engine.leave.inputs import LeaveTakenEvent
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket


def test_entry_pay_problem_names_missing_clause_and_hire() -> None:
    """The absence of a clause takes precedence over a missing hire date."""
    ccnl = load_ccnl("logistica-trasporto-confetra")
    level = ccnl.level_by_code("3")
    assert _entry_pay_problem(ccnl, level, None, "craft", None, None) == (
        "logistica-trasporto-confetra has no entry pay clause 'craft'"
    )
    rule = load_ccnl("studi-professionali-confprofessioni").entry_pay
    assert rule is not None
    assert _entry_pay_problem(ccnl, level, rule, None, None, None) == (
        "the entry pay needs Employment.employment_period"
    )


def test_enrolment_share_boundary() -> None:
    """The tenth does not settle; the eleventh settles in its own month."""
    ccnl = load_ccnl("impiegati-tecnici-agricoli")
    fund = next(f for f in ccnl.parameters.health_funds if f.code == "fia_sanitario")
    day = date(2026, 1, 1)
    assert _enrolment_share(
        fund, EmploymentPeriod(date(2026, 1, 10)), day, Decimal("0.5")
    ) == Decimal("0.5")
    assert (
        _enrolment_share(fund, EmploymentPeriod(date(2026, 1, 11)), day, Decimal("0.5"))
        == Decimal(11) / 12
    )
    assert _enrolment_share(
        fund, EmploymentPeriod(date(2026, 1, 11)), date(2026, 6, 1), Decimal("0.5")
    ) == Decimal(0)
    dismissed = EmploymentPeriod(
        date(2025, 1, 1), date(2026, 1, 31), TerminationCause.DISMISSAL
    )
    assert _enrolment_share(fund, dismissed, day, Decimal("0.5")) == Decimal(1)


def test_disabled_first_year_credit() -> None:
    """The first six months use the first minimum and credit a hiring fraction."""
    rules = LeaveRules(
        default_annual_days=Decimal(20),
        first_year_disabled_minimum=(Decimal(12), Decimal(6)),
    )
    facts = AccrualFacts(
        2026,
        6,
        MonthService(served=1, days=30),
        1,
        hired_on=date(2026, 6, 30),
        roles=frozenset({"disabled_law_68"}),
    )
    assert hire_year_credit(rules, facts, Decimal(20), Decimal(0), False) == (
        Decimal(144) / 7,
        Decimal(1),
        True,
    )
    other = AccrualFacts(
        2026,
        6,
        MonthService(served=1, days=30),
        1,
        hired_on=date(2026, 6, 30),
        roles=frozenset(),
    )
    assert hire_year_credit(rules, other, Decimal(20), Decimal(0), False) == (
        Decimal(20),
        Decimal(0),
        False,
    )


def test_abolished_credit_counts_excluded_day() -> None:
    """The first quadro day is counted but receives no credit."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(40)),),
        abolished_festivities=True,
        abolished_quadro_reduction_through=2026,
    )
    facts = AccrualFacts(
        2026, 1, MonthService(served=31, days=31), 1, festivities=1, quadro=True
    )
    assert _abolished_credit(permit, facts, facts.service, 0) == (Decimal(0), True, 1)
    assert _abolished_credit(permit, facts, facts.service, 1) == (Decimal(3), True, 2)
    assert _unknown_extra_hours(permit, facts) is False


def test_permit_validators_directly() -> None:
    """Each private validator accepts a plain ROL clause."""
    permit = PermitRules(
        bucket=LeaveBucket.ROL, annual_hours=(PermitHours(hours=Decimal(40)),)
    )
    assert permit._check_bucket_options() is True
    assert permit._check_absence_measure() is True
    assert permit._check_hour_tiers() is True
    invalid = permit.model_copy(
        update={"absences_by_day": True, "unpaid_days_unserved": True}
    )
    with pytest.raises(
        ValueError,
        match="worked_days_only are different measures: state one",
    ):
        invalid._check_absence_measure()


def test_leave_bucket_and_minimum_directly() -> None:
    """An event-only bucket is modelled; a short permit request is rejected."""
    event = LeaveTakenEvent(date(2026, 1, 1), LeaveBucket.ROL, Decimal(1))
    assert _bucket_modelled(event, None) is False
    assert (
        _bucket_modelled(
            event, LeaveTerms(None, "x", "1", by_event=frozenset({LeaveBucket.ROL}))
        )
        is True
    )
    permit = PermitRules(
        bucket=LeaveBucket.ROL,
        annual_hours=(PermitHours(hours=Decimal(40)),),
        minimum_taken_hours=Decimal(2),
    )
    rules = LeaveRules(default_annual_days=Decimal(20), permits=(permit,))
    assert _bucket_modelled(event, LeaveTerms(rules, "x", "1")) is True
    assert _check_minimum_taken(event, None) is True
    with pytest.raises(InvalidInputError, match="rol needs 2 hours") as caught:
        _check_minimum_taken(event, rules)
    assert caught.value.field == "LeaveTakenEvent.quantity"
    assert caught.value.feature == "leave"
