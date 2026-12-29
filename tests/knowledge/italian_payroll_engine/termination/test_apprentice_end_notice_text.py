"""Thirty days of notice at the end of an apprenticeship, FIPE and Turismo.

- FIPE art. 60 c. 4 (PDF p. 70): "Al termine del periodo di apprendistato le
  parti possono recedere dal contratto, ai sensi dell'articolo 2118 del
  codice civile, con un preavviso di trenta giorni decorrente dal medesimo
  termine";
- Turismo, accordo apprendistato 17 aprile 2012, art. 1 c. 4 (p. 2): "sarà
  tenuta a comunicarlo con un preavviso di trenta giorni decorrente dalla
  scadenza del periodo di formazione".

A level 4 apprentice hired on 1 April 2023 ends the training on 31 March
2026.  The employer withdraws with an act of 10 March and ends the
employment on 31 March: the notice runs from 1 April to 30 April, 30 days
none of them worked, one month of indemnity, whatever the band of the level
(by art. 208 and 187 a level 4 under five years has 20 days).  A worker who
resigns the same way owes the same 30 days to the employer.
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
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2023, 4, 1)
_TRAINING_END = date(2026, 3, 31)
_ACT = date(2026, 3, 10)
_CCNLS = ["pubblici-esercizi-fipe-angem", "turismo-federalberghi"]


_TRACKS = {"pubblici-esercizi-fipe-angem": "professionalizzante"}


def _run(ccnl_id: str, cause: TerminationCause) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Apprentice(
                    months_elapsed=35,
                    track=_TRACKS.get(ccnl_id),
                    training_ends_on=_TRAINING_END,
                    hired_on_unemployment_benefit=False,
                ),
                employment_period=EmploymentPeriod(_HIRED, _TRAINING_END, cause, False),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ACT),)),
        )
    )


@pytest.mark.parametrize("ccnl_id", _CCNLS, ids=_CCNLS)
def test_the_employer_owes_thirty_days_from_the_end_of_training(ccnl_id: str) -> None:
    """One month of indemnity, the notice from 1 to 30 April."""
    result = _run(ccnl_id, TerminationCause.DISMISSAL)

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["notice_first_day"] == "2026-04-01"
    assert due.inputs["notice_last_day"] == "2026-04-30"
    assert due.inputs["unworked_days"] == "30"
    assert due.inputs["indemnity_months"] == Decimal(1)


@pytest.mark.parametrize("ccnl_id", _CCNLS, ids=_CCNLS)
def test_the_worker_who_resigns_owes_the_same_thirty_days(ccnl_id: str) -> None:
    """The resignation at the end of training leaves 30 days unworked."""
    result = _run(ccnl_id, TerminationCause.RESIGNATION)

    (owed,) = (i for i in result.issues if i.code == "notice_owed_by_worker")
    assert "for 30 unworked days" in owed.message
