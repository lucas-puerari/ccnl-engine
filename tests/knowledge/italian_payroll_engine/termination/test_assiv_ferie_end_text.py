"""2013 arts. 85, 87 and 115, PDF pp. 60-61 and 79: unused ferie at exit.

The 5+1 rota earns 25 days a year. One April month earns 25/12 days;
at level 4, EUR 1,468.88/26 per day, hence EUR 117.70 for unused ferie.
A service fraction of no more than 15 days does not count as a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_ferie_left_at_the_end_of_a_full_month() -> None:
    """The signed 25-day annual entitlement settles at the daily 26th."""
    worker = Leaver(
        "vigilanza-privata-assiv", "4", date(2026, 4, 1), WorkerCategory.OPERAIO
    )
    result = terminate(worker, date(2026, 4, 30))
    assert amounts(result, "leave_ferie") == [Decimal("117.70")]


def test_no_month_of_ferie_for_fifteen_days_of_service() -> None:
    """Art. 87 credits fractions greater than 15 days, not 15 days."""
    worker = Leaver(
        "vigilanza-privata-assiv", "4", date(2026, 4, 16), WorkerCategory.OPERAIO
    )
    result = terminate(worker, date(2026, 4, 30))
    assert amounts(result, "leave_ferie") == []
