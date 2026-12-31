"""A resignation in the protected period of a parent, Turismo Federalberghi.

Ipotesi of 5 July 2024, art. 178 c. 5 (PDF p. 53, read on the page image):
"Nel caso di dimissioni presentate durante il periodo in cui è previsto il
divieto di licenziamento, la lavoratrice ha diritto [...] ad una indennità
pari a quella spettante in caso di preavviso, secondo le modalità previste
dall'articolo 187.  La disposizione di cui al presente comma si applica
anche al padre lavoratore che abbia fruito del congedo di paternità [...]
Nel caso di dimissioni di cui al presente comma, la lavoratrice o il
lavoratore non sono tenuti al preavviso."  The same as D.Lgs. 151/2001
art. 55 cc. 1 and 5, stated by ``EmploymentPeriod.naspi_case``.

A level 4 hired in 2016 resigns on 10 March 2026, effective the same day:
the employer pays the dismissal notice of art. 187 for over ten years of
service, 45 days to 24 April, one month and a half of indemnity; the
worker owes nothing.  The same resignation outside the protected period,
without just cause, leaves the worker owing the notice and the employer
nothing.

The other CCNLs that restate the rule pay the dismissal notice of their
own bands the same way: DMO Federdistribuzione art. 183, Industria turistica
(renewal of 21 December 2024, p. 33, c. 5; art. 138: 45 days), AGIDAE allegato 6,
Studi professionali art. 110, Terziario Confesercenti art. 200 and Turismo
Confesercenti 2018 art. 178 (hotels, travel agencies and the general part
share one notice table), and Pulizia artigianato art. 45 (2014, p. 28): two months
of a level 3 impiegato, from 16 March to 15 May; Acconciatura art. 32 (2022, pp.
20-21): twenty working days of a month of twenty-six, the week not being
stated.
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
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2016, 1, 1)
_ACT = date(2026, 3, 10)


def _run(
    case: NaspiCase | None,
    just_cause: bool | None,
    ccnl: str = "turismo-federalberghi",
    level: str = "4",
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 27),
            employment=Employment(
                ccnl_id=ccnl,
                level_code=level,
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    _ACT,
                    TerminationCause.RESIGNATION,
                    just_cause,
                    naspi_case=case,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(NoticeIndemnityEvent(_ACT),)),
        )
    )


@pytest.mark.census("turismo-federalberghi")
def test_the_employer_pays_the_notice_of_a_dismissal() -> None:
    """45 days of art. 187 unworked, no debt of the worker."""
    result = _run(NaspiCase.PROTECTED_MATERNITY, None)

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["protected_period"] == "true"
    assert due.inputs["just_cause"] == "none"
    assert due.inputs["notice_last_day"] == "2026-04-24"
    assert due.inputs["unworked_days"] == "45"
    assert due.inputs["indemnity_months"] == Decimal("1.5")
    assert not [i for i in result.issues if i.code == "notice_owed_by_worker"]


@pytest.mark.census("turismo-federalberghi")
def test_outside_the_protected_period_the_worker_owes_the_notice() -> None:
    """An ordinary resignation without just cause: the worker's debt."""
    result = _run(NaspiCase.ORDINARY, False)

    assert not [d for d in result.decisions if d.reason_code == "notice_indemnity_due"]
    assert [i for i in result.issues if i.code == "notice_owed_by_worker"]


@pytest.mark.parametrize(
    ("ccnl", "level", "days", "months"),
    [
        ("acconciatura-estetica-confartigianato", "3", "20", Decimal(20) / 26),
        ("dmo-federdistribuzione", "II", "60", Decimal(2)),
        ("industria-turistica-federturismo", "C2", "45", Decimal("1.5")),
        ("pulizia-artigianato-confartigianato", "3", "61", Decimal(2)),
        ("scuole-private-agidae", "L4", "61", Decimal(2)),
        ("studi-professionali-confprofessioni", "3S", "50", Decimal(50) / 30),
        ("terziario-confesercenti", "V", "45", Decimal("1.5")),
        ("turismo-confesercenti", "3", "61", Decimal(2)),
    ],
    ids=[
        "acconciatura-estetica-confartigianato",
        "dmo-federdistribuzione",
        "industria-turistica-federturismo",
        "pulizia-artigianato-confartigianato",
        "scuole-private-agidae",
        "studi-professionali-confprofessioni",
        "terziario-confesercenti",
        "turismo-confesercenti",
    ],
)
def test_the_other_ccnls_pay_the_notice_of_a_dismissal(
    ccnl: str, level: str, days: str, months: Decimal
) -> None:
    """Over ten years of service: the dismissal band of each CCNL, unworked."""
    result = _run(NaspiCase.PROTECTED_MATERNITY, None, ccnl, level)

    (due,) = (d for d in result.decisions if d.reason_code == "notice_indemnity_due")
    assert due.inputs["protected_period"] == "true"
    assert due.inputs["unworked_days"] == days
    assert due.inputs["indemnity_months"] == pytest.approx(months)
    assert not [i for i in result.issues if i.code == "notice_owed_by_worker"]
