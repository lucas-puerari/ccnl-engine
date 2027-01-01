"""Signed ABI art. 60 c. 12, PDF p. 155: full months and 1/360 annual pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_leave_tiers_start_only_after_five_and_ten_years() -> None:
    """Art. 60 c. 2, p. 153: 20 days through year 5, 22 through year 10, then 25."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = work.leave_rules
    days = [leave.annual_days(m, date(2026, 3, 31)) for m in (60, 61, 120, 121)]
    assert days == [Decimal(20), Decimal(22), Decimal(22), Decimal(25)]


def test_established_quadri_have_twenty_six_leave_days() -> None:
    """Art. 60 c. 3, p. 153: a quadro has 26 days after two years."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = work.leave_rules
    quadri = work.leave_rules_by_category[WorkerCategory.QUADRO]
    assert quadri.annual_days(0, date(2026, 3, 31)) == 26
    assert quadri.annual_days(24, date(2026, 3, 31)) == 26
    assert leave.annual_days(24, date(2026, 3, 31)) == 20


def test_area_3a4_earns_two_more_days_after_the_hire_year() -> None:
    """Art. 60 c. 2, PDF p. 153: 3A4 earns 22 days, other areas 20.

    At EUR 2742.34 monthly 3A1 pay, two days at 13/360 are EUR 198.06.
    The entitlement itself is stated in working days, irrespective of wages.
    """
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    area = work.leave_rules_by_level["3A4"]
    assert area.annual_days(2, date(2026, 3, 31)) == Decimal(22)
    assert area.annual_days(24, date(2026, 3, 31)) == Decimal(22)
    assert {LeaveBucket.ROL, LeaveBucket.BANCA_ORE} <= area.buckets
    assert work.leave_rules.annual_days(24, date(2026, 3, 31)) == Decimal(20)
    assert area.annual_days(121, date(2026, 3, 31)) == Decimal(25)


@pytest.mark.parametrize(
    ("hire", "twelfths"), [(date(2026, 3, 28), 20), (date(2025, 12, 31), 22)]
)
def test_3a4_annual_rate_changes_in_the_next_calendar_year(
    hire: date, twelfths: int
) -> None:
    """A fraction earns 20/12 days in the hire year, then 22/12 per month."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A4",
        employment_period=EmploymentPeriod(hire),
    )
    (ferie,) = (b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert ferie.accrued_twelfths == twelfths


def test_ferie_credits_the_whole_hiring_month_at_termination() -> None:
    """Signed ABI CCNL art. 60 cc. 2, 12, pp. 153, 155 and 3A1 table p. 296.

    A 20 March hire leaving on 31 March earns 20/12 days, worth
    (20/12) x (13 x EUR 2,742.34 / 360) = EUR 165.05.
    """
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2026, 3, 20), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )
    assert amounts(result, "leave_ferie") == [Decimal("165.05")]
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    accrual = work.leave_rules.ferie_accrual
    assert accrual is not None
    assert accrual.provenance is not None
    note = accrual.provenance.transformation
    assert note is not None
    assert "does not yet support" not in note


def test_a_full_march_of_ferie_left_at_termination() -> None:
    """3A1: 20/12 days * (13 * 2742.34 / 360) = EUR 165.05."""
    result = commercio_run(
        ccnl_id="bancari-abi",
        level_code="3A1",
        employment_period=EmploymentPeriod(
            date(2026, 3, 1), date(2026, 3, 31), TerminationCause.RESIGNATION
        ),
    )
    assert amounts(result, "leave_ferie") == [Decimal("165.05")]
