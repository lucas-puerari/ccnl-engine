"""Signed ABI appendix 1, PDF pp. 333-334: transferred service counts in full."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_original_hire_date_counts_before_the_company_adopts_abi() -> None:
    """Appendix 1, p. 334: the employer states original seniority.

    If the company switched in January 2025, a March 2022 hire reaches
    the 3A1 four-year EUR 49.54 step in March 2026; a new January 2025
    hire does not. The separate enterprise transition agreement is stated
    by the employer, not inferred from the current employer's adoption date.
    """
    old = _run("3A1", PayrollRun.regular(2026, 3), hired=date(2022, 3, 1))
    new = _run("3A1", PayrollRun.regular(2026, 3), hired=date(2025, 1, 1))
    assert old.period_gross - new.period_gross == Decimal("49.54")
