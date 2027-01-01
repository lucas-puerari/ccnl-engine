"""Energia e petrolio art. 50: a dismissal adds the days to the 15th or month end.

"se la data di decorrenza è diversa dal 15 o dal 30 (o 28 o 31) del mese, i
periodi [...] si considerano aumentati di un numero di giorni pari quelli
mancanti al 15 o al 30 (o 28 o 31) del mese."
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import half_or_end, notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_START = NoticeStart.FIFTEENTH_OR_MONTH_END_WITH_GAP
_D = TerminationCause.DISMISSAL


@pytest.mark.parametrize(
    ("day", "anchor"),
    [
        (date(2026, 3, 10), date(2026, 3, 15)),
        (date(2026, 3, 15), date(2026, 3, 15)),
        (date(2026, 3, 16), date(2026, 3, 31)),
        (date(2026, 2, 20), date(2026, 2, 28)),
        (date(2026, 4, 30), date(2026, 4, 30)),
    ],
)
def test_the_anchor_is_the_15th_or_the_month_end(day: date, anchor: date) -> None:
    """The day itself when it is one of them."""
    assert half_or_end(day) == anchor


@pytest.mark.parametrize(
    ("received", "months", "days", "first", "last", "added"),
    [
        (date(2026, 3, 9), 4, 0, date(2026, 3, 10), date(2026, 7, 14), 5),
        (date(2026, 3, 14), 4, 0, date(2026, 3, 15), date(2026, 7, 14), 0),
        (date(2026, 3, 19), 3, 0, date(2026, 3, 20), date(2026, 6, 30), 11),
        (date(2026, 3, 19), 3, 5, date(2026, 3, 20), date(2026, 7, 5), 11),
        (date(2026, 2, 19), 1, 0, date(2026, 2, 20), date(2026, 3, 27), 8),
    ],
)
def test_the_band_runs_from_the_anchor(
    received: date, months: int, days: int, first: date, last: date, added: int
) -> None:
    """Five band days extend June 30 to July 5, independently of the gap."""
    band = NoticeBand(levels=("1",), causes=(_D,), months=months, days=days)
    period = notice_period(band, received, _START)

    assert (period.first_day, period.last_day, period.added_days) == (
        first,
        last,
        added,
    )


def _due(received: date, cause: TerminationCause) -> Decimal | None:
    hired = date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="energia-petrolio-confindustria",
                level_code="5-1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, received, cause, False),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(received),)),
        )
    )
    due = [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    return due[0].amount if due else None


def test_a_dismissal_pays_the_added_days() -> None:
    """Group 5, up to two years: 3 months and 5 days of 2761.66."""
    assert _due(date(2026, 3, 9), _D) == Decimal("8745.27")


def test_a_dismissal_from_the_15th_adds_nothing() -> None:
    """Three months."""
    assert _due(date(2026, 3, 14), _D) == Decimal("8284.99")
