"""The leaves a CCNL keeps out of the seniority, by their reason."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan


@pytest.mark.parametrize(
    ("reason", "suspends", "thirteenth"),
    [("other", False, "1649.81"), ("drug_rehabilitation", None, "1512.32")],
    ids=["other", "named"],
)
def test_the_13th_of_a_year_with_the_leave(
    reason: str, suspends: bool | None, thirteenth: str
) -> None:
    """March on leave takes a twelfth off the 13th without the caller saying so.

    Level 4 in December 2026: 1197.07 + 442.41 + 10.33 = 1649.81; at 11/12,
    each rounded, 1097.31 + 405.54 + 9.47 = 1512.32.
    """
    march = AbsenceEvent(
        date(2026, 3, 2),
        Decimal("163.8"),
        end_date=date(2026, 3, 31),
        working_days=21,
        suspends_accrual=suspends,
        no_pay_due=True,
        reason=reason,
    )
    hired = date(2025, 1, 1)
    year = calculate_competence_year(
        year_plan(
            2026,
            "autoscuole-unasca",
            "4",
            events={3: (march,)},
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(hired, None),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    (run,) = (
        r
        for r in year.period_results
        if r.run is not None and r.run.run_kind.value == "thirteenth"
    )
    assert run.period_gross == Decimal(thirteenth)
