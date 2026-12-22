"""Chimica PMI art. 62: notice by group and area; training adds a month.

Renewal of 23 February 2026: "i termini di preavviso sono incrementati di n.
1 mese, fatta salva la rinuncia da parte dell'azienda."
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)
from ccnl_engine.termination.notice.service.rules import service_band
from ccnl_engine.termination.notice.services import NoticeTerms

if TYPE_CHECKING:
    from ccnl_engine.termination.notice.band.models import NoticeBand

_R, _D = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL
_HIRED = date(2024, 1, 1)


def _band(
    level: str,
    category: WorkerCategory,
    cause: TerminationCause = _D,
    hours: Decimal | None = None,
    day: date = date(2026, 3, 2),
) -> NoticeBand:
    rules = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert rules is not None
    terms = NoticeTerms(
        rules=rules.notice,
        level=level,
        seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ended_on=day,
        ended_by=cause,
        just_cause=False,
        permanent=True,
        monthly=Decimal(2000),
        yearly_payments=Decimal(14),
        rule="test",
        rule_version="test",
        category=category,
        training_hours=hours,
    )
    band, _ = service_band(terms, cause, day)
    assert band is not None
    return band


@pytest.mark.parametrize(
    ("level", "category", "expected"),
    [
        ("C", WorkerCategory.OPERAIO, (0, 15, True)),
        ("C", WorkerCategory.IMPIEGATO, (0, 15, False)),
        ("D", WorkerCategory.IMPIEGATO, (1, 0, False)),
        ("E", WorkerCategory.IMPIEGATO, (1, 15, False)),
        ("G", WorkerCategory.IMPIEGATO, (2, 0, False)),
        ("H", WorkerCategory.QUADRO, (4, 0, False)),
    ],
)
def test_the_band_by_group_and_area(
    level: str, category: WorkerCategory, expected: tuple[int, int, bool]
) -> None:
    """Two years: an operaio 15 working days, an impiegato by the area."""
    band = _band(level, category)

    assert (band.months, band.days, band.working_days) == expected


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("hours", "day", "months"),
    [
        (Decimal(8), date(2026, 3, 2), 2),
        (Decimal(0), date(2026, 3, 2), 1),
        (Decimal(8), date(2026, 2, 20), 1),
    ],
)
def test_training_adds_a_month_from_the_renewal(
    hours: Decimal, day: date, months: int
) -> None:
    """Level E, two years: 1 1/2 months, 2 1/2 after the training."""
    band = _band("E", WorkerCategory.IMPIEGATO, _R, hours, day)

    assert (band.months, band.days) == (months, 15)


@pytest.mark.census("chimica-affini-pmi-unionchimica")
def test_the_end_of_an_apprenticeship_gives_one_month() -> None:
    """Art. 62, p. 261: before the conversion "il termine [...] è di un mese".

    An apprentice of level C, paid as B in the second period, dismissed at
    the end of the training on 31 March 2026: (1,781.99 + 48.44) x 13 / 12 =
    1,982.97 for the 30 days from 1 April; the 15 working days of an operaio
    of level C were less.
    """
    ended = date(2026, 3, 31)
    hired = date(2023, 4, 1)
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id="chimica-affini-pmi-unionchimica",
                level_code="C",
                contract_type=Apprentice(
                    months_elapsed=35,
                    track="professionalizzante_C_H",
                    training_ends_on=ended,
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(hired, ended, _D, False),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(date(2026, 3, 10)),)),
        )
    )

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.amount == Decimal("1982.97")
    assert (due.inputs["notice_first_day"], due.inputs["notice_last_day"]) == (
        "2026-04-01",
        "2026-04-30",
    )
    assert [limit.id for limit in result.assurance.limitations] == [
        "chimica-affini-pmi-unionchimica/apprentice_notice_during_training"
    ]
