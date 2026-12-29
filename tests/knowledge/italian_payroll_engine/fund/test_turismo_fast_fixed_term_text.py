"""FAST for the apprentices and, on request, for the fixed terms of Turismo.

Art. 163 of the ipotesi of 5 July 2024 (p. 47, scan read on the page image):
"(2) [...] A decorrere dal 1° luglio 2009, devono essere iscritti al fondo
anche i lavoratori dipendenti assunti con contratto di apprendistato.
(3) E' consentita l'iscrizione di lavoratori dipendenti assunti con
contratto a tempo determinato di durata iniziale superiore a tre mesi, a
condizione che il lavoratore ne faccia richiesta al datore di lavoro per
iscritto all'atto dell'assunzione, assumendo a proprio carico l'intero onere
relativo ai periodi dell'anno non lavorati ed autorizzando la trattenuta del
relativo importo dalle competenze di fine rapporto. [...] (5) [...] tale
quota è pari a euro 15,00 per ciascun lavoratore iscritto, a carico del
datore di lavoro. (6) [...] A decorrere dal 1° luglio 2015 [...] 12,00 euro
mensili per ciascun iscritto, di cui 10,00 euro a carico del datore di
lavoro e 2,00 euro a carico del lavoratore."

A level 4 on a fixed term from 1 June to 30 September 2026 (four months,
over three) who asked to join (``Employment.fund_opt_ins``):

- June, the hiring: employer 15.00 + 10.00 = 25.00, worker 2.00;
- July: employer 10.00, worker 2.00;
- September, the end: employer 10.00, worker 2.00, and the whole 12.00 of
  October, November and December, 3 x 12.00 = 36.00, withheld from the final
  pay with the worker's share, 2.00 + 36.00 = 38.00 (the months of the
  calendar year after the end: worker-favourable reading, the fund does not
  cover the months before the hiring).

Without the request, or on a term from 1 June to 31 August (three months,
not over three), the fixed term has no FAST.  A professionalising apprentice
pays the 2.00 of the worker and costs the employer 10.00 (c. 2).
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
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_HIRED = date(2026, 6, 1)


def _fast(
    month: int,
    *,
    term_ends_on: date = date(2026, 9, 30),
    opt_ins: frozenset[str] = frozenset({"fast"}),
    contract: FixedTerm | Apprentice | None = None,
) -> dict[str, Decimal]:
    ended = term_ends_on if month == term_ends_on.month else None
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="turismo-federalberghi",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=contract
                or FixedTerm(renewals=0, term_ends_on=term_ends_on),
                employment_period=EmploymentPeriod(
                    _HIRED,
                    ended,
                    TerminationCause.MUTUAL_AGREEMENT if ended else None,
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                fund_opt_ins=opt_ins,
            ),
            employer=EmployerProfile(
                headcount=Headcount(20), contractual_funds=frozenset({"fast", "ebnt"})
            ),
            facts=PeriodFacts(),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("fast_")
    }


@pytest.mark.census("turismo-federalberghi")
@pytest.mark.parametrize(
    ("month", "expected"),
    [
        (6, {"er": "25.00", "solidarity": "2.50", "emp": "2.00"}),
        (7, {"er": "10.00", "solidarity": "1.00", "emp": "2.00"}),
        (9, {"er": "10.00", "solidarity": "1.00", "emp": "38.00"}),
    ],
    ids=["hiring", "july", "end"],
)
def test_a_fixed_term_on_request_joins_and_bears_the_months_left(
    *, month: int, expected: dict[str, str]
) -> None:
    """C. 3: the shares of the fund, and the whole charge of the months left."""
    assert _fast(month) == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.census("turismo-federalberghi")
def test_a_fixed_term_without_the_request_has_no_fast() -> None:
    """C. 3: the enrolment of a fixed term needs the worker's request."""
    assert _fast(7, opt_ins=frozenset()) == {}


@pytest.mark.census("turismo-federalberghi")
def test_a_term_of_three_months_cannot_join() -> None:
    """C. 3: only an initial term over three months joins."""
    assert _fast(7, term_ends_on=date(2026, 8, 31)) == {}


@pytest.mark.census("turismo-federalberghi")
def test_an_apprentice_is_enrolled() -> None:
    """C. 2: the apprentices are enrolled from 1 July 2009."""
    paid = _fast(7, opt_ins=frozenset(), contract=Apprentice(months_elapsed=1))
    assert (paid["er"], paid["emp"]) == (Decimal("10.00"), Decimal("2.00"))
