"""2013 art. 27 c. 4, PDF p. 30: keep scatti at a contractor change."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_old_contractors_steps_survive_the_new_hire() -> None:
    """Six steps since 2004: April 2026 IV is 1,468.88 + 6 x 21.13 = 1,595.66.

    Without the conventional tenure only the new firm's 2026 service counts:
    EUR 1,468.88. The new employer's actual hire date remains in the period.
    """
    new_hire = EmploymentPeriod(date(2026, 1, 1))
    inherited = commercio_run(
        seniority=SeniorityFact.since(
            date(2004, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=new_hire,
    )
    new_worker = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=new_hire,
    )
    assert inherited.period_gross == Decimal("1595.66")
    assert new_worker.period_gross == Decimal("1468.88")
