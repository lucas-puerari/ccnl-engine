"""Chimica affini PMI art. 8 (CCNL 17 December 2009, PDF p. 44), higher duties.

"In detta ipotesi, al lavoratore sarà corrisposta la retribuzione relativa alle nuove
mansioni se queste afferiscono a livello superiore."  DECLARED READING: the words
follow a case of reorganisation and hold for every assignment, as art. 2103 c.c.
pays the higher duties in all of them.

An operaio of level A, 1,690.69 in 2026, on duties of level B, 1,830.43, from 10 to
20 March: 6, 9 and 7 of the 22 weekdays of the month,

- minimo 461.10 + 748.81 + 537.95 = 1,747.86;
- the amount of art. 32, 8.83 and 10.17: 2.41 + 4.16 + 2.81 = 9.38;
- two scatti of level A, 20.66: art. 29 (p. 178), "manterrà l'importo degli scatti
  maturati" on a promotion, so the same on a stretch, where B has 23.76;
- a superminimo stays whole: no words absorb it.

Art. 33 (p. 186), "una 13° mensilità di importo ragguagliato alla retribuzione
globale di fatto percepita [...] in occasione della ricorrenza natalizia": paid on
the 28th, 1,690.69 after duties from 10 to 20 December and 1,830.43 when they go on
to the 30th.  The ferie of the stretch are in the pay of the month, and their days
do not change: 5 of the 20 of the year at the end of March (art. 21).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
    PeriodResult,
)
from italian_payroll_engine.events import LeaveBucket, LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentChange,
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_HIRED = date(2021, 3, 1)
_SENIORITY = SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS)


def _year(
    first: date, back: date, *events: LeaveTakenEvent
) -> dict[tuple[int, bool], PeriodResult]:
    """Return the runs of 2026 of a worker of level A on duties of B.

    The duties run from ``first`` to the day before ``back``; the ``events``
    are of March.

    Returns:
        The result of each run by month, true for the thirteenth.
    """
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="chimica-affini-pmi-unionchimica",
                level_code="A",
                contract_type=Permanent(),
                category=WorkerCategory.OPERAIO,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=_SENIORITY,
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                individual_elements=(IndividualElement("superminimo", Decimal(100)),),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            opening_state=fresh_tax_year(2026),
            employment_changes=(
                EmploymentChange(first, level_code="B"),
                EmploymentChange(back, level_code="A"),
            ),
            periods={3: PeriodFacts(events=events)},
        )
    )
    return {
        (r.period_id.month, "thirteenth" in r.pay_items[0].item_id): r
        for r in year.period_results
    }


_MARCH = (date(2026, 3, 10), date(2026, 3, 21))


def test_the_days_are_paid_at_the_higher_level() -> None:
    """March by stretches, then April as before."""
    months = _year(*_MARCH)

    assert paid(months[3, False], "base_salary_2026-03-regular") == Decimal("1747.86")
    assert paid(months[4, False], "base_salary_2026-04-regular") == Decimal("1690.69")


def test_what_the_worker_has_of_his_own_stays() -> None:
    """The amount of art. 32 follows the level, the rest is his, before and after."""
    months = _year(*_MARCH)
    march = months[3, False]

    assert paid(march, "ELEMENTO_PEREQUATIVO_2026-03-regular") == Decimal("9.38")
    for month in (2, 3, 4):
        line = f"seniority_2026-{month:02d}-regular"
        assert paid(months[month, False], line) == Decimal("20.66")
    assert paid(march, "superminimo_2026-03-regular") == Decimal(100)


@pytest.mark.parametrize(
    ("back", "amount"),
    [(date(2026, 12, 21), "1690.69"), (date(2026, 12, 31), "1830.43")],
    ids=["ended", "going-on"],
)
def test_the_thirteenth_is_on_the_pay_when_it_is_paid(back: date, amount: str) -> None:
    """Duties from 10 December, the thirteenth paid on the 28th."""
    thirteenth = _year(date(2026, 12, 10), back)[12, True]

    assert paid(thirteenth, "base_salary_2026-12-thirteenth") == Decimal(amount)


def test_the_ferie_of_the_stretch() -> None:
    """Five days from 11 March: no line of their own, and 5 of the year accrued."""
    ferie = LeaveTakenEvent(date(2026, 3, 11), LeaveBucket.FERIE, Decimal(5))
    march = _year(*_MARCH, ferie)[3, False]
    balances = march.closing_state.accrual.leave.balances
    (balance,) = (b for b in balances if b.bucket is LeaveBucket.FERIE)

    assert paid(march, "base_salary_2026-03-regular") == Decimal("1747.86")
    assert balance.accrued_twelfths == balance.taken_twelfths == Decimal(60)
