"""Hand oracles: Unionchimica art. 3, a quarter of the contract, six months at most.

In working days from the hire date, Mondays to Fridays without the holidays.

- Three months from 1 August 2026: 21 + 22 + 22 = 65, a quarter 16.25, 17 days.
- 2026 has 261 weekdays, seven of them holidays (1 and 6 January, 6 April, 1 May,
  2 June, 8 and 25 December): twelve months are 254 days, a quarter 63.5, 64.
- Past 24 months a quarter is more than six months: 36 months count as 24.  2027
  has 261 weekdays too, seven of them holidays (1 and 6 January, 29 March, 2
  June, 4 October, 1 November, 8 December): 508 days, a quarter is 127.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.term.rules import capped
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.integration.cumulation.models import (
        SicknessCumulation,
    )

_WORKER = SicknessWorker(fixed_term=True, holidays=load_national_holidays())


def _cumulation(ccnl_id: str) -> SicknessCumulation:
    rules = load_ccnl(ccnl_id).work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.cumulation is not None
    return rules.sickness_rules.cumulation


_OWN = _cumulation("chimica-affini-pmi-unionchimica")


@pytest.mark.parametrize(
    ("hired", "months", "days"),
    [
        (date(2026, 8, 1), 3, 17),
        (date(2026, 1, 1), 12, 64),
        (date(2026, 1, 1), 24, 127),
        (date(2026, 1, 1), 36, 127),
    ],
)
def test_a_quarter_of_the_working_days(hired: date, months: int, days: int) -> None:
    """At most the limit of the band."""
    worker = replace(_WORKER, hired_on=hired, contract_months=months)

    assert capped(_OWN, worker, 215) == days
    assert capped(_OWN, worker, 10) == 10
    assert capped(_OWN, replace(worker, fixed_term=False), 215) == 215


def test_without_the_hire_date_the_months_are_of_thirty_days() -> None:
    """A quarter of 90 days, 23; of 36 months, 180 days."""
    assert capped(_OWN, replace(_WORKER, contract_months=3), 215) == 23
    assert capped(_OWN, replace(_WORKER, contract_months=36), 215) == 180


def test_the_counts_in_calendar_days_keep_the_months() -> None:
    """Unimatica has the same quarter: twelve months are 90 days."""
    worker = replace(_WORKER, hired_on=date(2026, 1, 1), contract_months=12)

    assert capped(_cumulation("informatica-pmi-unimatica"), worker, 400) == 90
