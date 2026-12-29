"""The end of the advance of the INAIL indemnity, on the signed texts.

The employer advances it with its own treatment and stops with it:

- Energia e petrolio (PDF 129ad0c91a83, p. 106), art. 47 b): the worker hands
  over INAIL's part because "il trattamento economico di cui al presente
  articolo non è cumulabile";
- Metalmeccanica (PDF 4feefd5872ef, p. 156), art. 1: "Per l'eventuale periodo di
  infortunio [...] eccedente i limiti di cui sopra, il lavoratore percepirà il
  normale trattamento assicurativo";
- Autoscuole (PDF e8bf8811c5a5, p. 25), art. 23 D c. 7: "l'azienda corrisponderà
  al lavoratore l'intero trattamento di cui al presente articolo".

Two clauses give it no end:

- Gomma (PDF 2ec73cf8b463, p. 67), chiarimento 1: "L'azienda anticiperà ai
  lavoratori, anche se in prova, le indennità a carico dell'Inail";
- Farmacie municipalizzate (PDF 31dbf30a09f9, p. 25), art. 32 c. 9: "Le
  prestazioni economiche a carico dell'INAIL saranno anticipate dalle aziende".

Injury of 9 January 2026, worker hired on 1 January 2024. The INAIL daily
base gains x 14 / 12 for Energia and Farmacie, or x 13 / 12 for
Metalmeccanica and Gomma. The advance still ends on the same day.
"""

from __future__ import annotations

from datetime import date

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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

_HIRED = date(2024, 1, 1)
_IMPIEGATO, _OPERAIO = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO


def _advance(
    ccnl_id: str, level: str, category: WorkerCategory, until: date
) -> tuple[str, str, str]:
    """Pay the month of ``until``, the last day of the injury stated.

    Returns:
        The INAIL indemnity, what the payslip holds of it and its days.
    """
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(until.year, until.month),
            payment_date=until,
            employment=Employment(
                ccnl_id=ccnl_id,
                level_code=level,
                category=category,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, probation_until=date(2024, 3, 1)
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(WorkInjuryEvent(date(2026, 1, 9), until),)),
        )
    )
    decision = next(d for d in result.decisions if d.capability == "workplace_injury")
    line = [i for i in result.pay_items if i.item_id.endswith("_inail")]
    return (
        str(decision.inputs["indemnity"]),
        str(sum(i.amount for i in line)),
        str(sum(getattr(i, "absence_days", 0) for i in line)),
    )


@pytest.mark.parametrize(
    ("ccnl_id", "level", "category", "last", "ending", "after"),
    [
        (
            "energia-petrolio-confindustria",
            "4-1",
            _IMPIEGATO,
            date(2026, 8, 31),
            ("2856.03", "829.17", "9"),
            "2763.90",
        ),
        (
            "metalmeccanico-federmeccanica",
            "C3",
            _OPERAIO,
            date(2026, 7, 31),
            ("2175.22", "771.85", "11"),
            "2175.22",
        ),
        (
            "autoscuole-unasca",
            "4",
            _IMPIEGATO,
            date(2026, 9, 30),
            ("1346.31", "403.89", "9"),
            "1391.19",
        ),
    ],
)
def test_the_advance_ends_with_the_treatment(
    ccnl_id: str,
    level: str,
    category: WorkerCategory,
    last: date,
    ending: tuple[str, str, str],
    after: str,
) -> None:
    """The month it ends holds its days alone, the next one nothing.

    Energia: seven months to 9 August, 2,856.03 x 9 / 31 = 829.17.
    Metalmeccanica: 183 days to 11 July, 2,007.90 x 13 / 12 x 11 / 31 = 771.85.
    Autoscuole: eight months to 9 September, 1,346.31 x 9 / 30.
    """
    assert _advance(ccnl_id, level, category, last) == ending
    following = date(2026, 9, 30) if last.month == 8 else date(2026, last.month + 1, 31)
    assert _advance(ccnl_id, level, category, following) == (after, "0", "0")


def test_two_clauses_carry_it_on() -> None:
    """Gomma after 9 April: 2,072.06 a month, 2,011.18 in May.

    2,021.12 + 13.94 + 37.00 (Annex 1, p. 99, in art. 19 c. 2, p. 45):
    2,072.06 / 173 x 40 / 6 x 75% x 31 = 1,856.47; x 13 / 12 = 2,011.18.

    Farmacie advances INAIL through December and into January.
    """
    may = _advance(
        "gomma-plastica-federazione-gomma-plastica", "F", _OPERAIO, date(2026, 5, 31)
    )
    assert may == ("2011.18", "2011.18", "31")
    january = _advance(
        "farmacie-municipalizzate-assofarm", "1", _IMPIEGATO, date(2027, 1, 31)
    )
    assert january[0] == january[1]
    assert january[2] == "31"
