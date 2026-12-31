"""The notice of Vigilanza privata ASSIV, art. 139 of the CCNL of 8 April 2013.

Page 96 of the PDF (p. 95 of the text), read on the page image: "a) fino a
cinque anni di servizio compiuti: - mesi due per il Quadro e il primo
livello; - mesi uno per il secondo livello; - giorni quindici per gli altri
livelli; b) oltre i cinque anni e fino a dieci anni [...] mesi tre per il
Quadro e il primo livello [...] oltre i dieci anni di servizio: mesi
quattro per il Quadro e il primo livello.  I termini di preavviso decorrono
dalla metà o dalla fine del mese."

A dismissal received on 10 March 2026 runs from 16 March: four months for a
Quadro over ten years (to 15 July), three for a first level between five
and ten, one for the second level, fifteen days for the fourth (to 30
March).  A resignation in the protected period of a parent (art. 129, D.Lgs.
151/2001 art. 55) is paid the same notice by the employer.
"""

from __future__ import annotations

from datetime import date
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
from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision

pytestmark = pytest.mark.census("vigilanza-privata-assiv")

_ACT = date(2026, 3, 10)


def _due(
    level: str,
    hired: date,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    case: NaspiCase | None = None,
    just_cause: bool = False,
) -> CalculationDecision:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="vigilanza-privata-assiv",
                level_code=level,
                category=WorkerCategory.QUADRO
                if level == "Q"
                else WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    hired,
                    _ACT,
                    cause,
                    None if case else just_cause,
                    naspi_case=case,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ACT),)),
        )
    )
    code = (
        "notice_not_owed"
        if just_cause and cause is TerminationCause.DISMISSAL
        else "notice_indemnity_due"
    )
    (decision,) = (d for d in result.decisions if d.reason_code == code)
    return decision


@pytest.mark.parametrize(
    ("level", "hired", "last_day"),
    [
        ("Q", date(2014, 1, 1), "2026-07-15"),
        ("1", date(2019, 1, 1), "2026-06-15"),
        ("1", date(2023, 1, 1), "2026-05-15"),
        ("2", date(2014, 1, 1), "2026-04-15"),
        ("4", date(2014, 1, 1), "2026-03-30"),
    ],
    ids=[
        "quadro-over-ten",
        "first-five-to-ten",
        "first-up-to-five",
        "second",
        "fourth",
    ],
)
def test_the_band_of_the_level_and_the_service(
    level: str, hired: date, last_day: str
) -> None:
    """From the 16th after the act, by level and completed years."""
    due = _due(level, hired)

    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == last_day


def test_a_dismissal_for_just_cause_has_no_notice_indemnity() -> None:
    """2013 art. 138 p. 96: 'senza preavviso, per giusta causa'."""
    result = _due("4", date(2014, 1, 1), just_cause=True)
    assert result.amount == 0


def test_a_resignation_for_just_cause_is_paid_the_notice() -> None:
    """Art. 138 p. 96: no worked notice; worker-favourable indemnity."""
    due = _due("4", date(2014, 1, 1), TerminationCause.RESIGNATION, just_cause=True)
    assert due.inputs["notice_last_day"] == "2026-03-30"
    assert due.amount is not None
    assert due.amount > 0


def test_a_protected_resignation_is_paid_the_notice() -> None:
    """Art. 129: the mother who resigns gets the notice of a dismissal."""
    due = _due(
        "4",
        date(2014, 1, 1),
        TerminationCause.RESIGNATION,
        NaspiCase.PROTECTED_MATERNITY,
    )

    assert due.inputs["protected_period"] == "true"
    assert due.inputs["notice_last_day"] == "2026-03-30"
