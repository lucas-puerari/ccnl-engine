"""ANIEM art. 71: the days up to the middle or the end of the month add up.

"I termini di cui sopra decorrono dalla metà o dalla fine di ciascun mese,
considerandosi come maggior termine di preavviso i giorni eventualmente
intercorrenti tra la effettiva comunicazione e la metà o la fine del mese."
"""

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
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.rules import notice_period
from italian_payroll_engine.termination.notice.types import NoticeStart

_GAP = NoticeStart.FIRST_OR_SIXTEENTH_WITH_GAP
_BAND = NoticeBand(levels=("6",), causes=(TerminationCause.DISMISSAL,), months=2)


@pytest.mark.parametrize(
    ("received", "first", "last", "added"),
    [
        (date(2026, 3, 10), date(2026, 3, 11), date(2026, 5, 15), 5),
        (date(2026, 3, 15), date(2026, 3, 16), date(2026, 5, 15), 0),
        (date(2026, 3, 31), date(2026, 4, 1), date(2026, 5, 31), 0),
        (date(2026, 3, 20), date(2026, 3, 21), date(2026, 5, 31), 11),
    ],
)
def test_the_notice_runs_from_the_day_after_to_the_band_from_the_half_month(
    received: date, first: date, last: date, added: int
) -> None:
    """2 months on an act of 10 March: 11 March to 15 May, 5 days added."""
    period = notice_period(_BAND, received, _GAP)

    assert (period.first_day, period.last_day, period.added_days) == (
        first,
        last,
        added,
    )


def _indemnity(
    received: date,
    ccnl_id: str = "edilizia-pmi-confapi-aniem",
    level: str = "6",
    category: WorkerCategory | None = None,
) -> tuple[Decimal | None, dict[str, object]]:
    hired = date(2025, 1, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired, received, TerminationCause.DISMISSAL, False
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(received),),
                ordinary_hours_worked=ContributableHours(Decimal(40)),
            ),
        )
    )
    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    return due.amount, dict(due.inputs)


def test_the_added_days_are_paid() -> None:
    """Level 6, act of 2 March: 2 months and 13 days of 2916.06."""
    amount, inputs = _indemnity(date(2026, 3, 2))

    assert amount == Decimal("7095.75")
    assert inputs["notice_days"] == "74"


def test_an_act_of_the_15th_adds_nothing() -> None:
    """The notice starts on the 16th: two months, 61 days."""
    amount, inputs = _indemnity(date(2026, 3, 15))

    assert amount == Decimal("5832.12")
    assert inputs["notice_days"] == "61"


def test_level_4_needs_the_category() -> None:
    """Level 4 holds operai (7 days) and impiegati (1 1/2 months)."""
    work = load_ccnl("edilizia-pmi-confapi-aniem").work_rules
    assert work is not None
    assert work.notice is not None
    hired = date(2025, 1, 1)
    operaio = work.notice.band(
        "4", TerminationCause.DISMISSAL, 14, WorkerCategory.OPERAIO, hired
    )
    impiegato = work.notice.band(
        "4", TerminationCause.RESIGNATION, 14, WorkerCategory.IMPIEGATO, hired
    )

    assert operaio is not None
    assert (operaio.days, operaio.starts) == (7, NoticeStart.DAY_AFTER)
    assert impiegato is not None
    assert (impiegato.months, impiegato.days) == (0, 22)


def test_ancpl_adds_the_days_too() -> None:
    """ANCPL art. 101, level 5, act of 2 March: 1 1/2 months and 13 days."""
    amount, inputs = _indemnity(
        date(2026, 3, 2), "edilizia-cooperative-ancpl", "5", WorkerCategory.IMPIEGATO
    )

    assert amount == Decimal("5122.82")
    assert inputs["notice_days"] == "59"


@pytest.mark.census("edilizia-cooperative-ancpl")
def test_an_ancpl_operaio_has_a_week_from_the_day_after() -> None:
    """Accord of 3 March 2022, p. 18: 7 working days of 26 up to three years.

    From 3 to 10 March, a Sunday inside: eight days of the calendar.
    """
    amount, inputs = _indemnity(
        date(2026, 3, 2), "edilizia-cooperative-ancpl", "2", WorkerCategory.OPERAIO
    )

    assert amount == Decimal("491.26")
    assert inputs["notice_days"] == "8"
