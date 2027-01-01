"""The days of a fixed-term florovivaista the run does not know."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.term.policies import (
    DAYS_UNKNOWN,
)
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.agri_builders import (
    FLOWERS,
    otd_run,
    posted,
)

D = Decimal
_LONG_AGO = date(2025, 9, 1)


@pytest.mark.census("operai-agricoli-florovivaisti")
@pytest.mark.parametrize(
    ("known", "top_up", "codes"),
    [
        (None, "86.95", [DAYS_UNKNOWN]),
        (0, "86.95", []),
        (30, "66.35", []),
        (45, None, []),
    ],
)
def test_the_45_days_of_the_year_on_the_payslip(
    known: int | None, top_up: str | None, codes: list[str]
) -> None:
    """26 days of March: 15 of them after 30 of an earlier injury, none after 45."""
    injury = WorkInjuryEvent(
        date(2026, 3, 2), date(2026, 3, 31), top_up_days_in_year=known
    )
    result = otd_run(
        "20", injury, sector=FLOWERS, employment_period=EmploymentPeriod(_LONG_AGO)
    )
    amount = posted(result).get("evt0_intg")
    assert amount == (None if top_up is None else D(top_up))
    assert [i.code for i in result.issues if i.code == DAYS_UNKNOWN] == codes
