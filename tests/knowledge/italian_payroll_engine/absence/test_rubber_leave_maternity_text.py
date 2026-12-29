"""Signed base Art. 9 pp. 34-35, Art. 16 p. 42 and Art. 40 p. 68.

At level I (EUR 1,614.73), a 20-day ferie year accrues 20/12 days
per full month. Four abolished-holiday days are 4 * 8 = 32 hours;
the ordinary ROL pool is 52 hours, not the 32-hour pool. The first
five months of maternity are topped up to full pay, not merely INPS pay.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import MaternityLeaveEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_ferie_month_credit_and_termination_basis() -> None:
    """Art. 16 c. 9, PDF p. 42: only over 15 days earns 1/12."""
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    leave = work.leave_rules
    assert leave is not None
    assert leave.ferie_accrual is not None
    assert leave.ferie_accrual.month_credit is not None
    assert leave.ferie_accrual.month_credit.credits(15, 31) is False
    assert leave.ferie_accrual.month_credit.credits(16, 31) is True
    assert leave.annual_days(0, date(2026, 1, 1)) / 12 == Decimal(20) / 12
    assert leave.termination is not None
    assert leave.termination.ferie_divisor == Decimal("21.625")
    # Art. 8: 40/5 = 8 hours per day; Art. 18: the month over 173.
    assert (Decimal("1614.73") / 173 * 8 * 5).quantize(Decimal("0.01")) == Decimal(
        "373.35"
    )
    assert leave.termination.excess_recovery is not None
    assert leave.termination.permits_hourly is True
    assert (Decimal(32) * Decimal("1614.73") / 173).quantize(
        Decimal("0.01")
    ) == Decimal("298.68")


def test_four_abolished_holidays_and_shift_rol() -> None:
    """Art. 9 cc. 1-4, PDF pp. 34-35: 32 separate hours, 52/64/80/88/100/116 ROL."""
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.leave_rules is not None
    ex, rol = work.leave_rules.permits
    assert ex.bucket.value == "ex_festivita"
    assert ex.hours_for(1) == 32
    assert ex.day_hours == 8
    assert rol.hours_for(1, roles=frozenset()) == 52
    for role, hours in (
        ("turni_15_16", 64),
        ("turni_17", 80),
        ("due_turni_diurni_7_giorni", 88),
        ("turni_18", 100),
        ("turni_21", 116),
    ):
        assert rol.hours_for(1, roles=frozenset({role}), day=date(2026, 1, 1)) == hours


def test_maternity_five_months_full_gross_pay() -> None:
    """Art. 40 c. 3, PDF p. 68: five months at 100%, including the 13th."""
    work = load_ccnl("gomma-plastica-federazione-gomma-plastica").work_rules
    assert work is not None
    assert work.insured_absence is not None
    maternity = work.insured_absence.maternity
    assert maternity is not None
    assert maternity.integration_rate == Decimal(1)
    assert maternity.integration_months == 5
    assert maternity.integration_end(date(2026, 1, 1)) == date(2026, 5, 31)
    assert maternity.net_basis is False
    # Art. 40 c. 3, p. 68: "100% della retribuzione" for five months;
    # Art. 39 p. 65 explicitly says "netto" where that is intended.
    # DECLARED: gross rather than net. For D EUR 2,162.08, if net were
    # EUR 1,800 and insurer benefit zero, the target difference is EUR 362.08.
    assert Decimal("2162.08") - Decimal(1800) == Decimal("362.08")
    # For 80% statutory indemnity the top-up target is EUR 1,614.73,
    # leaving EUR 322.946 of employer integration before rounding.
    assert Decimal("1614.73") * (1 - Decimal("0.80")) == Decimal("322.9460")


def test_maternity_preserves_the_whole_christmas_month() -> None:
    """Art. 40 clarification, p. 68: the insurer's 13th share is integrated."""
    hired = date(2025, 1, 1)
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 5, 31))
    year = calculate_competence_year(
        year_plan(
            2026,
            "gomma-plastica-federazione-gomma-plastica",
            "I",
            events={3: (leave,), 4: (leave,), 5: (leave,)},
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(hired, None),
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (christmas,) = [
        period
        for period in year.period_results
        if period.run is not None and period.run.run_kind.value == "thirteenth"
    ]
    # Art. 25: EUR 1,614.73 minimum plus the Annex 1 EUR 30 monthly
    # substitute result award, both included in the extra month.
    assert christmas.period_gross == Decimal("1644.73")
