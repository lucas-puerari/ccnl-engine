"""Signed ABI art. 60 c. 12, PDF p. 155: full months and 1/360 annual pay."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.inputs import EmploymentPeriod, TerminationCause
from tests.knowledge.ccnl_engine.employment.builders import amounts, commercio_run

pytestmark = pytest.mark.census("bancari-abi")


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
