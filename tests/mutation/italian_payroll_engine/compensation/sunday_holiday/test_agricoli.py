"""Holidays on a Sunday of the operai agricoli and florovivaisti, Area2.

Art. 41: up to 2026 the national holidays of the law and 4 November,
celebrated on the first Sunday of November, with 4 October, which note 1
of the article calls national from 2026; from 1 January 2027 the
festività infrasettimanali too.  Art. 42: the florovivaisti have every
listed holiday on a Sunday.  1398.09 / 26 = 53.77 a day; a florovivaista
is paid 8.50259 x 169 = 1436.94 a month (art. 50), 55.27 a day.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("operai-agricoli-florovivaisti")


def _paid(year: int, month: int, subsector: str | None = None) -> list[str]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(10), subsector=subsector),
            period_id=PeriodId(year=year, month=month),
            payment_date=date(year, month, 27),
            ccnl_id="operai-agricoli-florovivaisti",
            level_code="Area2",
            opening_state=PeriodState.zero(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    return [
        f"{d.inputs['days']}:{d.amount}"
        for d in result.decisions
        if d.capability == "sunday_holiday" and d.amount
    ]


@pytest.mark.parametrize(
    ("year", "month", "subsector", "paid"),
    [
        (2026, 11, None, ["2026-11-01:53.77"]),
        (2026, 10, None, ["2026-10-04:53.77"]),
        (2027, 8, None, ["2027-08-15:53.77"]),
        (2027, 11, None, ["2027-11-07:53.77"]),
        (2026, 10, "florovivaisti", ["2026-10-04:55.27"]),
        (2026, 11, "florovivaisti", ["2026-11-01,2026-11-01:110.53"]),
        (2027, 11, "florovivaisti", ["2027-11-07:55.27"]),
    ],
    ids=[
        "4-november",
        "4-october-2026",
        "15-august-2027",
        "4-november-2027",
        "florovivaisti",
        "florovivaisti-ognissanti-and-4-november",
        "florovivaisti-4-november-2027",
    ],
)
def test_the_holidays_on_a_sunday(
    year: int, month: int, subsector: str | None, paid: list[str]
) -> None:
    """The art. 41 list grows in 2027; the florovivaisti have it already.

    4 November is on the first Sunday of the month: in 2026 that is Ognissanti
    too, and the florovivaisti have the two quotas (art. 42 has both on a Sunday).
    """
    assert _paid(year, month, subsector) == paid


def test_the_added_holidays_start_on_their_day() -> None:
    """The clause pays 15 August from 2027 only."""
    rules = load_ccnl("operai-agricoli-florovivaisti").work_rules
    assert rules is not None
    clause = rules.sunday_holidays
    assert clause is not None
    assert "08-15" not in clause.holidays_on(date(2026, 12, 31))
    assert "08-15" in clause.holidays_on(date(2027, 1, 1))
