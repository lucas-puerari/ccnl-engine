"""Ratei settled at the end of an employment with a month not worked.

Commercio level 4 hired on 1 January 2026, resigning on 30 April, 20
hours from 1 March, a vertical part time that does not work February (or
April).  The months worked accrue the ratei and weigh them by their
hours: January at full time, March and April at half time make three
ratei worth two at full time, 297.30 each extra month; with April not
worked, 2.5 at full time.  The competence year, the tax year, the plan
resumed on March and April computed alone agree.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    NaspiCase,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    HIRED,
    commercio_l4,
    year,
)
from tests.knowledge.italian_payroll_engine.paths import four_paths

_END = EmploymentPeriod(
    HIRED,
    date(2026, 4, 30),
    ended_by=TerminationCause.RESIGNATION,
    just_cause=False,
    naspi_case=NaspiCase.ORDINARY,
)
_HALF = EmploymentChange(date(2026, 3, 1), weekly_hours=WeeklyHours(Decimal(20)))


@pytest.mark.parametrize(
    ("idle", "each"), [(2, Decimal("297.30")), (4, Decimal("371.61"))]
)
def test_the_settlement_counts_and_weighs_the_months_worked(
    idle: int, each: Decimal
) -> None:
    """The same ratei, weight and April on the four paths."""
    worker = replace(
        commercio_l4(_END),
        work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {idle}),
    )
    paths = four_paths(year(worker, changes=(_HALF,)), "2026-04-regular")

    summaries = paths.summaries()
    assert all(s == summaries["competence"] for s in summaries.values())
    extras = [
        i.amount for i in paths.single.pay_items if i.kind == "extra_month_earning"
    ]
    assert extras == [each, each]
