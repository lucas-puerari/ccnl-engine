"""A notice in working days: the worker's week, holidays excluded.

Acconciatura ed estetica art. 38: level 3, "20 giorni lavorativi", from any
day.  An act received on Sunday 1 February 2026 opens the notice on Monday 2
February: on a five-day week it ends on Friday 27 February (four weeks); on
a six-day week on Tuesday 24 February (three weeks and two days).  An act
received on Sunday 19 April 2026 meets Saturday 25 April and Friday 1 May:
on a six-day week both are skipped, and the twentieth day is Thursday 14
May instead of Tuesday 12 May.  The indemnity is the pay of the calendar
days the notice covers; a band in months pays its months and days.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import EmploymentPeriod, NaspiCase, WorkerCategory
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)


@pytest.mark.parametrize("received", [date(2026, 2, 1), date(2026, 2, 4)])
def test_the_weekday_of_the_act_does_not_change_the_indemnity(received: date) -> None:
    """Acconciatura level 3: a Sunday or a Wednesday act pays 20/26 of 1,594.67."""
    worker = replace(
        commercio_l4(),
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code="3",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            received,
            TerminationCause.DISMISSAL,
            just_cause=False,
            naspi_case=NaspiCase.ORDINARY,
        ),
    )
    facts = replace(RESIDENT_ALGHERO, events=(NoticeIndemnityEvent(received),))
    result = PayrollEngine.bundled().calculate_period(
        period(worker, 2, facts=facts, payment_date=date(2026, 2, 28))
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal("1226.67")
