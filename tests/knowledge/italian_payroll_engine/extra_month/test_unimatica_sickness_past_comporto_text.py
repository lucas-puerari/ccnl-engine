"""Informatica PMI (Unimatica): the thirteenth of a sickness past the comporto.

Agreement of 9 July 2018, art. 72 (p. 81), impiegati: "I periodi di assenza per
malattia ed infortunio, nei limiti della conservazione al posto [...] saranno
utilmente computati ai fini della tredicesima mensilità"; art. 64 (p. 78), operai:
"nei limiti della conservazione del posto previsti dal presente CCNL".  A month
counts with more than 15 days.

The post is kept 12 months, 15 for an apprentice (p. 40), a quarter of the contract
for a fixed term (p. 21), and an absence over a month leaves 90 days out of the
count (p. 76).  Ill from 1 July 2025:

- 365 + 90 days end on 28 September 2026: October and November do not count;
- 24 months of contract, 180 + 90 days, to 27 March 2026: April to November;
- an apprentice, 456 + 90 days, to 28 December 2026: every month counts;
- a certified disability adds 90 days in which "non decorrerà la retribuzione e
  l'anzianità in riferimento ad ogni [istituto]" (renewal of 8 April 2025, p. 7):
  the same as the others.

The year pays them, level 5 with no increment, 1,529.38 + 525.47 + 10.33 = 2,065.18:

- the permanent worker, 10 twelfths: 1,720.98;
- twelve months of contract from 1 January 2026, ill from 10 February, 90 + 90 days
  to 8 August: January to July and December, 8 twelfths, 1,376.79.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    CompetenceYearPlan,
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PeriodFacts,
)
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_NONE: frozenset[str] = frozenset()


def _matured(
    ill_from: date,
    category: WorkerCategory = IMPIEGATO,
    roles: frozenset[str] = _NONE,
    apprentice: Apprentice | None = None,
    fixed_term: FixedTerm | None = None,
    seniority: SeniorityFact | None = None,
) -> int:
    ill = SicknessEpisode(
        "long",
        ill_from,
        date(2026, 11, 30),
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )
    result = run(
        12,
        ccnl="informatica-pmi-unimatica",
        level="5",
        category=category,
        roles=roles,
        apprentice=apprentice,
        fixed_term=fixed_term,
        seniority=seniority,
        hired=date(2025, 1, 1),
        week=(39, 39),
        earlier=(ill,),
        funds=frozenset({"enfea_salute", "bilateralita_confapi"}),
    )
    (window,) = result.closing_state.accrual.extra_month_windows
    return int(window.matured)


@pytest.mark.parametrize(
    ("category", "roles", "months"),
    [
        pytest.param(IMPIEGATO, _NONE, 10, id="impiegato"),
        pytest.param(OPERAIO, _NONE, 10, id="operaio"),
        pytest.param(IMPIEGATO, frozenset({"certified_disability"}), 10, id="disabled"),
    ],
)
def test_the_months_past_the_comporto_do_not_count(
    category: WorkerCategory, roles: frozenset[str], months: int
) -> None:
    """January to September, and December at work again."""
    assert _matured(date(2025, 7, 1), category, roles) == months


@pytest.mark.parametrize(
    ("ill_from", "months"),
    [
        pytest.param(date(2025, 7, 18), 10, id="to-15-october"),
        pytest.param(date(2025, 7, 19), 11, id="to-16-october"),
    ],
)
def test_a_month_counts_with_sixteen_days_within_the_comporto(
    ill_from: date, months: int
) -> None:
    """455 days from 18 July end on 15 October, a day later on the 16th."""
    assert _matured(ill_from) == months


def test_a_fixed_term_counts_to_a_quarter_of_the_contract() -> None:
    """January to March and December."""
    assert _matured(date(2025, 7, 1), fixed_term=FixedTerm(planned_months=24)) == 4


def test_an_apprentice_counts_fifteen_months() -> None:
    """The whole year."""
    second = Apprentice(20, track="professionalizzante_36")

    assert _matured(date(2025, 7, 1), apprentice=second) == 12


def test_an_illness_before_the_permanent_hire_of_an_apprentice() -> None:
    """The increments run from 1 January 2026 (p. 40), the comporto does not."""
    since = SeniorityFact.since(date(2026, 1, 1), SenioritySource.EMPLOYER_RECORDS)

    assert _matured(date(2025, 7, 1), seniority=since) == 10


@pytest.mark.parametrize(
    ("contract", "hired", "ill_from", "amount"),
    [
        pytest.param(
            Permanent(), date(2025, 1, 1), date(2025, 7, 1), "1720.98", id="permanent"
        ),
        pytest.param(
            FixedTerm(planned_months=12),
            date(2026, 1, 1),
            date(2026, 2, 10),
            "1376.79",
            id="twelve-months",
        ),
    ],
)
def test_the_year_pays_the_months_within_the_comporto(
    contract: Permanent | FixedTerm, hired: date, ill_from: date, amount: str
) -> None:
    """The thirteenth of December, computed from the runs of the year."""
    ill = SicknessEpisode(
        "long",
        ill_from,
        date(2026, 11, 30),
        hospital_stays=(),
        serious_illness=False,
        excluded_comporto_days=(),
    )
    months = [m for m in range(1, 12) if date(2026, m, 28) >= ill_from]
    year = PayrollEngine.bundled().calculate_competence_year(
        CompetenceYearPlan(
            year=2026,
            employment=Employment(
                ccnl_id="informatica-pmi-unimatica",
                level_code="5",
                roles=_NONE,
                contract_type=contract,
                category=IMPIEGATO,
                employment_period=EmploymentPeriod(hired, None),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            default_facts=PeriodFacts(),
            periods={
                f"2026-{m:02d}-regular": PeriodFacts(events=(ill,)) for m in months
            },
        )
    )

    paid = [
        item.amount
        for result in year.period_results
        for item in result.pay_items
        if item.item_id == "base_salary_2026-12-thirteenth"
    ]
    assert paid == [Decimal(amount)]
