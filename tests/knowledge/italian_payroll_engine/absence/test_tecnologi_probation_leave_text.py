"""Technologists' pay during new probation leave and remote working."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_original_technologist_post_pays_nothing_during_new_probation() -> None:
    """Physical p. 113: deduct the EUR 2,878.15 sequence salary, not area pay."""
    result = commercio_run(
        AbsenceEvent(
            date(2026, 10, 1),
            Decimal(156),
            end_date=date(2026, 10, 31),
            no_pay_due=True,
            suspends_accrual=True,
            reason="public_probation",
        ),
        month=10,
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 2, 25)),
    )
    assert result.unpaid_absence_deduction == Decimal("2878.15")
    assert result.paid_gross == Decimal(0)


@pytest.mark.parametrize("mode", ["agile_work", "remote_work"])
def test_distance_work_keeps_sequence_salary(mode: str) -> None:
    """Arts. 11(4) and 16(3), pp. 23 and 27: the EUR 2,878.15 salary stays whole."""
    result = commercio_run(
        ccnl_id="universita-tecnologi-aran",
        level_code="TECNOLOGO",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2026, 2, 25)),
        roles=frozenset({mode}),
    )
    assert amounts(result, "base_salary") == [Decimal("2878.15")]
