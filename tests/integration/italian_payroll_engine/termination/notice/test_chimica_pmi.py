"""Chimica PMI art. 62: notice by group and area; training adds a month.

Renewal of 23 February 2026: "i termini di preavviso sono incrementati di n.
1 mese, fatta salva la rinuncia da parte dell'azienda."  Art. 77: "Il presente
CCNL decorre dalla data del 01.01.2026".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_R, _D = TerminationCause.RESIGNATION, TerminationCause.DISMISSAL
_HIRED = date(2024, 1, 1)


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
                category=WorkerCategory.OPERAIO,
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
    assert result.assurance.limitations == ()


def _dismissed(level: str, category: WorkerCategory | None) -> PeriodResult:
    """Return the March 2026 run of a worker hired in 2024, dismissed at once.

    Returns:
        The result of the run.
    """
    ended = date(2026, 3, 31)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=ended,
            employment=Employment(
                ccnl_id="chimica-affini-pmi-unionchimica",
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, ended, _D, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(ended),)),
        )
    )


@pytest.mark.census("chimica-affini-pmi-unionchimica")
@pytest.mark.parametrize(
    ("level", "category", "last"),
    [
        ("B", WorkerCategory.OPERAIO, "2026-04-18"),
        ("B", WorkerCategory.IMPIEGATO, "2026-04-15"),
        ("C", WorkerCategory.OPERAIO, "2026-04-18"),
        ("C", WorkerCategory.IMPIEGATO, "2026-04-15"),
        ("D", WorkerCategory.OPERAIO, "2026-04-18"),
        ("D", WorkerCategory.IMPIEGATO, "2026-04-30"),
    ],
    ids=[
        "B-operaio",
        "B-impiegato",
        "C-operaio",
        "C-impiegato",
        "D-operaio",
        "D-impiegato",
    ],
)
def test_the_category_of_the_worker_sets_the_notice(
    level: str, category: WorkerCategory, last: str
) -> None:
    """Art. 11 (p. 56) puts impiegati and operai in B, C and D.

    Two years of service, from 1 April 2026: an operaio 15 working days,
    Monday to Saturday without Easter Monday, an impiegato half a month at B
    and C (I and II area), a month at D (III).
    """
    result = _dismissed(level, category)

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_last_day"] == last


@pytest.mark.parametrize("level", ["B", "C", "D"])
def test_the_notice_asks_for_a_category_not_stated(level: str) -> None:
    """No indemnity and a question, not the terms of one of the two groups."""
    result = _dismissed(level, None)

    assert "notice_category_unknown" in {issue.code for issue in result.issues}
    assert not [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
