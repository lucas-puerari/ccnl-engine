"""Gomma plastica art. 56: the notice of a dismissal past ten years at level E.

Signed text of 16 September 2020, cc. 6-7: two months for levels E and F past
ten years of service, running from the middle or the end of a month.  Dismissed
on 10 March 2026 after 122 months: from 16 March to 15 May.  The indemnity is
two months of the pay of art. 19 c. 2 with the thirteenth (art. 2121 c.c.):
(2,074.83 + 5 x 13.94 + 39.00) x 13 / 12 x 2 = 4,730.98.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)


@pytest.mark.census("gomma-plastica-federazione-gomma-plastica")
def test_two_months_past_ten_years_at_level_e() -> None:
    """The indemnity of the whole term, not worked."""
    act = date(2026, 3, 10)
    period = EmploymentPeriod(
        date(2016, 1, 1), act, TerminationCause.DISMISSAL, just_cause=False
    )
    result = commercio_run(
        NoticeIndemnityEvent(act),
        ccnl_id="gomma-plastica-federazione-gomma-plastica",
        level_code="E",
        category=WorkerCategory.OPERAIO,
        employment_period=period,
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")

    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-03-16",
        "2026-05-15",
    )
    assert amounts(result, "2026-03-regular_evt0") == [Decimal("4730.98")]
