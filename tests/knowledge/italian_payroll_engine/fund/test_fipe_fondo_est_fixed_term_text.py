"""Fondo Est, on request, for the fixed terms of the Pubblici esercizi.

Art. 186 of the renewal of 5 June 2024 (p. 18): "(8) E' consentita
l'iscrizione di lavoratori dipendenti assunti con contratto a tempo
determinato di durata iniziale superiore a tre mesi, a condizione che il
lavoratore ne faccia richiesta all'azienda per iscritto all'atto
dell'assunzione, assumendo a proprio carico l'intero onere relativo ai
periodi dell'anno non lavorati ed autorizzando la trattenuta del relativo
importo dalle competenze di fine rapporto. L'ammontare dei contributi e della
quota di iscrizione è determinato ai sensi di quanto previsto ai commi 4 e
5".  The contribution is 12.00 a month from the employer alone, 15.00 from
January 2027; the enrolment fee 15.00, 8.00 for a part-time worker.

A level 4 on a fixed term from 1 June to 30 September 2026 who asked to join
(``Employment.fund_opt_ins``):

- June, the hiring: employer 15.00 + 12.00 = 27.00;
- July: employer 12.00;
- September, the end: employer 12.00, and October, November and December
  withheld from the worker, 3 x 12.00 = 36.00.

Without the request, or on a term of three months, no Fondo Est.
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
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    SeniorityFact,
    SenioritySource,
)

_CCNL = "pubblici-esercizi-fipe-angem"
_HIRED = date(2026, 6, 1)


def _est(
    month: int,
    *,
    term: date = date(2026, 9, 30),
    opt_ins: frozenset[str] = frozenset({"fondo_est"}),
    left: date | None = None,
) -> dict[str, Decimal]:
    end = left or term
    ended = end if month == end.month else None
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=FixedTerm(renewals=0, term_ends_on=term),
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
                headcount=Headcount(20), contractual_funds=frozenset({"fondo_est"})
            ),
            facts=PeriodFacts(),
        )
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("fondo_est_") and not i.item_id.endswith("solidarity")
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("month", "expected"),
    [
        (6, {"er": "27.00"}),
        (7, {"er": "12.00"}),
        (9, {"er": "12.00", "emp": "36.00"}),
    ],
    ids=["hiring", "july", "end"],
)
def test_a_fixed_term_on_request_joins_and_bears_the_months_left(
    month: int, expected: dict[str, str]
) -> None:
    """C. 8: the shares of the fund, and the whole charge of the months left."""
    assert _est(month) == {k: Decimal(v) for k, v in expected.items()}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_fixed_term_without_the_request_has_no_fondo_est() -> None:
    """C. 8: the enrolment needs the worker's request."""
    assert _est(7, opt_ins=frozenset()) == {}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_a_term_of_three_months_cannot_join() -> None:
    """C. 8: only an initial term over three months joins."""
    assert _est(7, term=date(2026, 8, 31)) == {}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_fee_of_the_firm_is_not_repeated_on_the_worker() -> None:
    """Hired on 1 June, left on 30 June: 6 x 12.00, without the 15.00 of c. 3."""
    paid = _est(6, left=date(2026, 6, 30))
    assert paid == {"er": Decimal("27.00"), "emp": Decimal("72.00")}
