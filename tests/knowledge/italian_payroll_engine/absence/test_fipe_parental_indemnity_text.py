"""FIPE parental leave: the INPS indemnity alone, the tredicesima whole.

Renewal of 5 June 2024 (signed scan, sha256 b133dcca1351...), art. 199
c. 9 (p. 21): "Durante il periodo di congedo parentale [...] il genitore
che ne fruisce ha diritto a una indennità, calcolata secondo quanto
previsto dall'art. 23 del D. Lgs. 151 del 2001, pari al 30% della
retribuzione elevata, in alternativa tra i genitori, per la durata massima
di un mese fino al sesto anno di vita del bambino, alla misura dell'80 per
cento"; c. 12: "Nessuna indennità è dovuta dal datore di lavoro per tutto
il periodo di congedo di maternità e parentale, fatto salvo quanto
previsto agli artt. 183 e 184".  The clause restates D.Lgs. 151/2001 art.
34 as it stood in 2024 (one month at 80%); the law in force in 2026 pays
three months at 80% to a child under six (L. 207/2024), which the run
applies: the CCNL adds no top-up of its own.

Art. 183 c. 4 (p. 17): "i periodi di congedo parentale devono essere
computati ai fini dell'integrale maturazione e corresponsione della
tredicesima mensilità"; art. 201 c. 5 (p. 22) agrees.

Level 4, hired 1 January 2024, March 2026 all in parental leave, child
born 1 June 2025, no leave taken before:

- the month of February pays 1,652.69 (June 2025 tranche); INPS art. 23
  adds the ratei of the two extra months: 1,652.69 x 14 / 12 = 1,928.14,
  a day 1,928.14 / 30 = 64.2713;
- 80% of it, 51.4170, on the 31 days of March: 1,593.93;
- the month's pay is deducted whole (1,652.69) and no employer
  integration is posted: the bundle records c. 12 (insured_absence
  parental_none), so the run applies the CCNL treatment, which is the
  statutory indemnity alone;
- the tredicesima of December 2026 is the whole pay then in force,
  1,692.69, as without the leave.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import cache
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.issue.rules import NOT_MODELLED
from italian_payroll_engine.events import ParentalLeaveEvent, ParentalLeaveTaken
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.year.competence.services import calculate_competence_year
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.year.results import CompetenceYearResult

_FIPE = "pubblici-esercizi-fipe-angem"
_HIRED = date(2024, 1, 1)
_MARCH = ParentalLeaveEvent(
    date(2026, 3, 1), date(2026, 3, 31), date(2025, 6, 1), ParentalLeaveTaken(0, 0, 0)
)


@cache
def _year(leave: bool) -> CompetenceYearResult:
    return calculate_competence_year(
        year_plan(
            2026,
            _FIPE,
            "4",
            events={3: (_MARCH,)} if leave else None,
            category=WorkerCategory.IMPIEGATO,
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _result(leave: bool, run_id: str) -> PeriodResult:
    return next(
        r for r in _year(leave).period_results if r.run and r.run.run_id == run_id
    )


def _items(leave: bool, run_id: str) -> dict[str, Decimal]:
    result = _result(leave, run_id)
    return {
        i.item_id.removesuffix(f"_{run_id}").removeprefix(f"{run_id}_"): i.amount
        for i in result.pay_items
    }


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_parental_month_takes_the_statutory_indemnity_only() -> None:
    """80% of 64.2713 on 31 days, 1,593.93; the pay deducted; no top-up."""
    march = _items(True, "2026-03-regular")

    result = _result(True, "2026-03-regular")
    decision = next(d for d in result.decisions if d.capability == "parental_leave")

    assert march["evt0_inps"] == Decimal("1593.93")
    assert march["evt0_abs"] == Decimal("1652.69")
    assert "evt0_intg" not in march
    assert decision.reason_code == "ccnl_treatment_applied"
    assert NOT_MODELLED not in {i.code for i in result.issues}


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_parental_month_keeps_the_whole_thirteenth() -> None:
    """The tredicesima of 2026 is 1,692.69 with and without the leave."""
    with_leave = _items(True, "2026-12-thirteenth")["base_salary"]
    without = _items(False, "2026-12-thirteenth")["base_salary"]

    assert with_leave == without == Decimal("1692.69")
