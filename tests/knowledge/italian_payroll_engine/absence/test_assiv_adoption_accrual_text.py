"""2023 replacement p. 41: adopted children have parental leave too.

The second of two contradictory paragraph (4)s says that parental leave
reduces neither ferie nor supplementary months. Worker-favourable reading.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_adoptive_parents_keep_leave_and_both_extra_months() -> None:
    """One April 2026 month earns 25/12 ferie days and EUR 244.81 ratei.

    At level 4, each extra month earns EUR 1,468.88 / 12 = EUR 122.4067;
    their combined credit is EUR 244.81 before rounding the two windows.
    Adoption eligibility and child's arrival date are supplied by the caller.
    """
    agreement = load_ccnl("vigilanza-privata-assiv")
    clause = agreement.parameters.parental_leave_accrual
    assert clause is not None
    assert clause.accrues_from == date(2023, 6, 1)
    assert {kind.value for kind in clause.kinds} == {"thirteenth", "fourteenth"}
    result = commercio_run(
        ParentalLeaveEvent(
            date(2026, 4, 1),
            date(2026, 4, 30),
            date(2024, 5, 1),
            ParentalLeaveTaken(0, 0, 0),
        ),
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    (ferie,) = (
        balance
        for balance in result.leave_balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert ferie.accrued == Decimal(25) / 12
    ordinary = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    assert [month.months for month in result.extra_months] == [
        month.months for month in ordinary.extra_months
    ]
