"""Employer-declared grades for mixed duties and consecutive higher duties."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.change.rules import MonthSegment
from italian_payroll_engine.employment.category.models import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation.test_higher_duties_stretch_text import (  # noqa: E501
    _base,
)

CCNL = "gomma-plastica-federazione-gomma-plastica"


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_continuous_mixed_duties_use_employer_stated_h_grade() -> None:
    """For continuous H duties the firm grades H, not occasional I pay."""
    low = _base(CCNL, WorkerCategory.OPERAIO, "I", 3)
    high = _base(CCNL, WorkerCategory.OPERAIO, "H", 3)
    assert (low, high, high - low) == (
        Decimal("1614.73"),
        Decimal("1796.11"),
        Decimal("181.38"),
    )


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_thirty_consecutive_days_require_declared_grade_except_replacement() -> None:
    """On day 31 the employer grades H; replacement remains I with H duty pay."""
    promoted = _base(CCNL, WorkerCategory.OPERAIO, "H", 3)
    temporary = _base(
        CCNL,
        WorkerCategory.OPERAIO,
        "I",
        3,
        (MonthSegment(date(2026, 3, 1), "H"),),
    )
    assert promoted == Decimal("1796.11")
    assert temporary == promoted
    assert _base(CCNL, WorkerCategory.OPERAIO, "I", 3) == Decimal("1614.73")
