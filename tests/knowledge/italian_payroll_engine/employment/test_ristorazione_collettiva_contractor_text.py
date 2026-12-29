"""Ristorazione collettiva: the worker a new contractor takes over.

CCNL of 8 February 2018, title X (PDF pp. 154-157):

- art. 229 c. 1: the employment with the new contractor is "ex novo";
- art. 230 c. 2: it counts "ai soli fini del computo di cui all'articolo 182",
  the increments, "l'intero periodo di servizio prestato senza interruzione
  presso la gestione uscente";
- art. 230 c. 3: who is hired for other duties keeps a pay "globalmente pari a
  quello percepito"; the excess is absorbed only "in occasione di successivi
  passaggi di livello, o in virtù di specifici accordi".

Hired by the new contractor on 1 September 2025, in service with the outgoing
one from 1 September 2012, level 4:

- August 2026: 13 years, three increments, 3 x 33.05 = 99.15;
- dismissed on 31 August 2026: twenty days of notice, of the first five years
  with the new contractor, (1,652.69 x 14 + 99.15 x 13) / 12 x 20 / 30 =
  1,357.03; the 45 days of the whole service were 3,053.33;
- taken over at level 5, 1,543.86 in August: the 108.83 lost stays as an
  element of its own; the rise of September to 1,580.09 does not absorb it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.fipe_cases import CATERING, amount, run

pytestmark = pytest.mark.census("pubblici-esercizi-fipe-angem-ristorazione-collettiva")

_TAKEN_OVER = date(2025, 9, 1)
_WHOLE_SERVICE = SeniorityFact.since(
    date(2012, 9, 1), SenioritySource.EMPLOYMENT_CONTRACT
)


def test_the_old_service_counts_for_the_increments() -> None:
    """Art. 230 c. 2: three increments eleven months after the hire."""
    result = run(
        8,
        ccnl=CATERING,
        hired=_TAKEN_OVER,
        employment={"seniority": _WHOLE_SERVICE},
    )

    assert amount(result, "seniority_2026-08-regular") == Decimal("99.15")


def test_the_old_service_does_not_count_for_the_notice() -> None:
    """Art. 229 c. 1: the band of an employment of one year."""
    day = date(2026, 8, 31)
    result = run(
        8,
        ccnl=CATERING,
        period=EmploymentPeriod(
            _TAKEN_OVER, day, TerminationCause.DISMISSAL, just_cause=False
        ),
        events=(NoticeIndemnityEvent(day),),
        employment={"seniority": _WHOLE_SERVICE},
    )

    assert amount(result, "_evt0") == Decimal("1357.03")


@pytest.mark.parametrize(("month", "base"), [(8, "1543.86"), (9, "1580.09")])
def test_the_pay_of_the_old_duties_is_kept(month: int, base: str) -> None:
    """Art. 230 c. 3: 1,652.69 - 1,543.86 = 108.83, not absorbed by a rise."""
    kept = IndividualElement(
        "ad_personam_cambio_gestione", Decimal("108.83"), absorbable=False
    )
    result = run(
        month,
        ccnl=CATERING,
        hired=_TAKEN_OVER,
        employment={"level_code": "5", "individual_elements": (kept,)},
    )

    assert amount(result, f"base_salary_2026-0{month}-regular") == Decimal(base)
    assert amount(
        result, f"ad_personam_cambio_gestione_2026-0{month}-regular"
    ) == Decimal("108.83")
