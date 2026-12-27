"""Signed ABI art. 60 c. 12, PDF p. 155: full months and 1/360 annual pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_leave_tiers_start_only_after_five_and_ten_years() -> None:
    """Art. 60 c. 2, p. 153: 20 days through year 5, 22 through year 10, then 25."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = work.leave_rules
    days = [leave.annual_days(m, date(2026, 3, 31)) for m in (60, 61, 120, 121)]
    assert days == [Decimal(20), Decimal(22), Decimal(22), Decimal(25)]


def test_area_four_and_quadri_have_their_own_leave_band() -> None:
    """Art. 60 cc. 2-3, p. 153: after two years 3A4 gets 22, QD gets 26 days."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.leave_rules is not None
    leave = work.leave_rules
    assert leave.annual_days(24, date(2026, 3, 31), frozenset({"abi_3a4"})) == 22
    assert leave.annual_days(24, date(2026, 3, 31), frozenset({"quadro"})) == 26
    assert leave.annual_days(24, date(2026, 3, 31)) == 20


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
