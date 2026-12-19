"""Pelli: the notice in probation, of an apprentice and of a protected mother.

Definitive text of 22 December 2023:

- art. 32 (PDF p. 63): "Durante il periodo di prova la risoluzione del
  rapporto di lavoro potrà essere richiesta, da ciascuna delle due parti, in
  qualsiasi momento, senza preavviso né indennità sostitutiva";
- art. 72 (PDF p. 107): "In caso di dimissioni del lavoratore prima della
  scadenza del periodo di apprendistato professionalizzante sono applicabili
  il periodo di preavviso e la relativa indennità sostitutiva di cui agli
  artt 81, 89 e 98": an impiegato of level 4 under five years owes half of
  one month and a half, 22 days;
- Allegato VIII with D.Lgs. 151/2001 art. 55: the mother who resigns in the
  protected period is paid the notice of a dismissal, two months and a half
  for an impiegato of level 4 over ten years (art. 98), from 16 March to
  30 May 2026.
"""

from __future__ import annotations

from datetime import date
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
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.causes import NaspiCase
from ccnl_engine.employment.period.inputs import TerminationCause
from ccnl_engine.events import NoticeIndemnityEvent
from ccnl_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from ccnl_engine.employment.inputs import Contract
    from ccnl_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")

_ACT = date(2026, 3, 10)


def _run(
    contract: Contract,
    hired: date,
    cause: TerminationCause,
    *,
    probation: date | None = None,
    case: NaspiCase | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pelli-cuoio-industria-assopellettieri",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    hired,
                    _ACT,
                    cause,
                    None if case else False,
                    probation_until=probation,
                    naspi_case=case,
                ),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(
                events=(NoticeIndemnityEvent(_ACT, withheld_from_worker=True),)
            ),
        )
    )


def _notice(result: PeriodResult) -> dict[str, dict[str, object]]:
    return {
        d.reason_code: dict(d.inputs)
        for d in result.decisions
        if d.capability == "termination_notice"
    }


@pytest.mark.parametrize(
    "cause", [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION]
)
def test_no_notice_in_probation(cause: TerminationCause) -> None:
    """Art. 32: either party, at any time, no notice nor indemnity."""
    result = _run(Permanent(), date(2026, 2, 1), cause, probation=date(2026, 4, 15))

    assert set(_notice(result)) == {"notice_not_owed_in_probation"}
    assert not [i for i in result.pay_items if "notice" in i.item_id]


def test_an_apprentice_who_resigns_owes_the_notice() -> None:
    """Art. 72: the 22 days of an impiegato of level 4 under five years."""
    apprentice = Apprentice(
        months_elapsed=14,
        training_ends_on=date(2027, 1, 31),
        hired_on_unemployment_benefit=False,
    )
    result = _run(apprentice, date(2025, 1, 1), TerminationCause.RESIGNATION)

    owed = _notice(result)["notice_withheld_from_worker"]
    assert owed["unworked_days"] == "22"


def test_a_protected_mother_is_paid_the_dismissal_notice() -> None:
    """Allegato VIII: two months and a half from 16 March, to 30 May."""
    result = _run(
        Permanent(),
        date(2014, 1, 1),
        TerminationCause.RESIGNATION,
        case=NaspiCase.PROTECTED_MATERNITY,
    )

    due = _notice(result)["notice_indemnity_due"]
    assert due["protected_period"] == "true"
    assert (due["notice_first_day"], due["notice_last_day"]) == (
        "2026-03-16",
        "2026-05-30",
    )
