"""Autoscuole: a work injury in the probation, by hand.

Signed CCNL of 28 February 2023, art. 23 D c. 1 (p. 25): "Ai lavoratori non in
prova" the treatment of the CCNL.  Within the probation the law alone: the day
of the injury in full, 60% for the three days after it (art. 73 D.P.R.
1124/1965), then INAIL, which pays the worker itself.

Level 4, hired on 1 April 2026 with a trial of three months, injured on
Wednesday 10 June and back on Monday 22.  The month has 22 days of pay, and each
element of it (minimo 1057.07, contingenza 442.41, EDR 10.33) is rounded apart:
seven working days from 11 to 19 June are 336.34 + 140.77 + 3.29 = 480.40; the
two of the waiting period (11 and 12) are 96.10 + 40.22 + 0.94 = 137.26, of
which 60% is 82.36.  C. 5 withholds parts of an indemnity set against the pay of
the CCNL: with none of it, nothing is kept for the 13th, the 14th or the ferie.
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2026, 4, 1)
_INJURY = WorkInjuryEvent(date(2026, 6, 10), date(2026, 6, 21))


def _june(probation_until: date | None) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                category=WorkerCategory.IMPIEGATO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(
                    _HIRED, None, probation_until=probation_until
                ),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=(_INJURY,)),
            opening_state=fresh_tax_year(2026),
        )
    )


def _lines(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "evt0" in i.item_id and i.amount
    }


def _codes(result: PeriodResult) -> set[str]:
    return {i.code for i in result.issues}


@pytest.mark.census("autoscuole-unasca")
def test_an_injury_in_the_probation_has_the_pay_of_the_law() -> None:
    """480.40 out, 82.36 for the waiting days, no top-up and no advance."""
    june = _june(date(2026, 6, 30))
    assert _lines(june) == {"abs": Decimal("480.40"), "crnz": Decimal("82.36")}
    assert "injury_probation_unknown" not in _codes(june)


@pytest.mark.census("autoscuole-unasca")
def test_past_the_probation_the_waiting_days_are_in_full() -> None:
    """With the trial over on 9 June: 137.26 for the two days, and the top-up."""
    lines = _lines(_june(date(2026, 6, 9)))
    assert lines["crnz"] == Decimal("137.26")
    assert {"inail", "intg"} <= set(lines)


def test_an_unstated_probation_is_asked_for() -> None:
    """Hired ten weeks before: the treatment is paid and the fact is asked."""
    june = _june(None)
    assert _lines(june)["crnz"] == Decimal("137.26")
    assert "injury_probation_unknown" in _codes(june)


@pytest.mark.census("autoscuole-unasca")
def test_nothing_is_withheld_later_for_an_injury_in_the_probation() -> None:
    """The ferie of the INAIL base are asked for past the trial alone."""
    parts = {"inail_ferie_pay"}
    within, past = (_june(date(2026, 6, day)) for day in (30, 9))

    assert parts.isdisjoint(i.fact for i in within.issues)
    assert parts <= {i.fact for i in past.issues}
