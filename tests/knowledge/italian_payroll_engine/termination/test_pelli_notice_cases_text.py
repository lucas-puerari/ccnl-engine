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
- art. 31 (PDF p. 55): a fixed-term worker who resigns before the term owes
  the notice of arts. 81, 89 and 98, "Per i lavoratori con qualifica di
  operaio è confermato il preavviso di una settimana lavorativa": 7 days
  for an operaio, 22 for an impiegato of level 4;
- art. 51 (PDF pp. 84-86): "Il lavoratore che non accetti il trasferimento
  avrà diritto al preavviso, o alla relativa indennità sostitutiva", but the
  impiegato of level 6 or 5 whose hiring reserved the transfer, who "non
  avrà diritto, in caso di licenziamento, né al preavviso né alla relativa
  indennità sostitutiva": a dismissal without just cause, or with it;
- Allegato VIII with D.Lgs. 151/2001 art. 55: the mother who resigns in the
  protected period is paid the notice of a dismissal, two months and a half
  for an impiegato of level 4 over ten years (art. 98), from 16 March to
  30 May 2026.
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
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.employment.inputs import Contract
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("pelli-cuoio-industria-assopellettieri")

_ACT = date(2026, 3, 10)


def _run(
    contract: Contract,
    hired: date,
    cause: TerminationCause,
    *,
    probation: date | None = None,
    case: NaspiCase | None = None,
    category: WorkerCategory = WorkerCategory.IMPIEGATO,
    level: str = "4",
    just_cause: bool = False,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id="pelli-cuoio-industria-assopellettieri",
                level_code=level,
                category=category,
                contract_type=contract,
                employment_period=EmploymentPeriod(
                    hired,
                    _ACT,
                    cause,
                    None if case else just_cause,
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


@pytest.mark.parametrize(
    ("category", "days"),
    [(WorkerCategory.OPERAIO, "7"), (WorkerCategory.IMPIEGATO, "22")],
    ids=["operaio", "impiegato"],
)
def test_a_fixed_term_resigned_early_owes_the_notice(
    category: WorkerCategory, days: str
) -> None:
    """Art. 31: one week for the operaio, the art. 98 half term otherwise."""
    term = FixedTerm(renewals=0, term_ends_on=date(2026, 9, 30))
    result = _run(
        term, date(2025, 10, 1), TerminationCause.RESIGNATION, category=category
    )

    owed = _notice(result)["notice_withheld_from_worker"]
    assert owed["unworked_days"] == days


@pytest.mark.parametrize(
    ("level", "reserved", "reason"),
    [
        ("4", False, "notice_indemnity_due"),
        ("6", True, "notice_not_owed"),
    ],
    ids=["refused-transfer", "reserved-at-hiring"],
)
def test_a_refused_transfer_is_a_dismissal(
    level: str, *, reserved: bool, reason: str
) -> None:
    """Art. 51: the notice of a dismissal, none when the hiring reserved it."""
    result = _run(
        Permanent(),
        date(2014, 1, 1),
        TerminationCause.DISMISSAL,
        level=level,
        just_cause=reserved,
    )

    assert reason in _notice(result)
