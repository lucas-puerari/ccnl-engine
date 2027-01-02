"""Aziende termali art. 44 point 4 (PDF pp. 53-54): contracts of up to 4 months.

"III. Alle lavoratrici/ai lavoratori assunti con contratto di lavoro a tempo
determinato con durata pari o inferiore a quattro mesi, l'integrazione di cui
al precedente comma II è corrisposta nelle misura del 100% limitatamente ai
primi due eventi di malattia, mentre dal terzo evento di malattia in poi si
applica unicamente quanto previsto dalla lettera d)": nothing for the first
two days, 50% for the third.  The others have 66% at the third event, 50% at
the fourth.

March 2026, level 5, 1,464.11 a month: a day is 8 hours of 1,464.11 / 173.33,
67.58.  Events of three days, Monday to Wednesday, from 2 March:

- the first two are paid in full, 202.73 and 202.72 (the cent of the running
  total of the month);
- the third 0.5 x 67.58 = 33.79 for four months, 3 x 0.66 x 67.58 = 133.80 for
  five;
- the fourth 33.80 (the same cent) and 3 x 0.50 x 67.58 = 101.37.

II d): from the fifth event of the year the first two days have nothing and
the third 50%.  Each element of the pay is rounded on its own hours, so 16
hours are 135.14, 24 are 202.73 and the third day 67.59: half is 33.80.
"""

from __future__ import annotations

from dataclasses import replace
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
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import SicknessEpisode
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)
from italian_payroll_engine.sickness.cumulation.year.contract_length.rules import (
    CONTRACT_LENGTH_UNKNOWN,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("aziende-termali-federterme")

_HIRED = date(2026, 1, 1)
_SHORT, _LONG = FixedTerm(planned_months=4), FixedTerm(planned_months=5)
_PERMANENT, _UNSTATED = Permanent(), FixedTerm()


def _run(
    contract: FixedTerm | Permanent,
    events: int,
    category: WorkerCategory,
    *,
    exempt: bool = False,
    in_january: int = 0,
) -> PeriodResult:
    episodes = tuple(
        SicknessEpisode(
            episode_id=f"event-{n + 1}",
            started_on=date(2026, 3, 2 + 7 * n),
            ended_on=date(2026, 3, 4 + 7 * n),
            short_absence_exempt=exempt,
        )
        for n in range(events)
    )
    zero = PeriodState.zero()
    earlier = tuple(
        SicknessEpisode(
            episode_id=f"january-{n + 1}",
            started_on=date(2026, 1, 5 + 7 * n),
            ended_on=date(2026, 1, 7 + 7 * n),
            short_absence_exempt=False,
        )
        for n in range(in_january)
    )
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 31),
            employment=Employment(
                ccnl_id="aziende-termali-federterme",
                level_code="5",
                category=category,
                roles=frozenset(),
                contract_type=contract,
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=episodes),
            opening_state=replace(
                zero, accrual=replace(zero.accrual, sickness_episodes=earlier)
            ),
        )
    )


def _paid(result: PeriodResult) -> list[Decimal]:
    """Return the pay of the waiting days of each event.

    Returns:
        The amounts, in the order of the events.
    """
    return [i.amount for i in result.pay_items if i.item_id.endswith("_crnz")]


@pytest.mark.parametrize(
    "category",
    [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO],
    ids=["operaio", "impiegato"],
)
@pytest.mark.parametrize(
    ("contract", "from_the_third"),
    [
        pytest.param(_SHORT, ("33.79", "33.80"), id="four-months"),
        pytest.param(_LONG, ("133.80", "101.37"), id="five-months"),
        pytest.param(_PERMANENT, ("133.80", "101.37"), id="permanent"),
    ],
)
def test_the_first_days_of_each_event(
    contract: FixedTerm | Permanent,
    from_the_third: tuple[str, str],
    category: WorkerCategory,
) -> None:
    """Four events: the first two in full whatever the contract."""
    result = _run(contract, 4, category)

    expected = ("202.73", "202.72", *from_the_third)
    assert _paid(result) == [Decimal(amount) for amount in expected]
    assert CONTRACT_LENGTH_UNKNOWN not in {i.code for i in result.issues}


def test_the_fifth_event_pays_half_of_its_third_day_alone() -> None:
    """Four events in January, then Monday to Wednesday, 9-11 March."""
    result = _run(_PERMANENT, 1, WorkerCategory.OPERAIO, in_january=4)

    assert _paid(result) == [Decimal("33.80")]


def test_an_unstated_length_is_asked_from_the_third_event() -> None:
    """The rates of a longer contract, and a blocker that names the fact."""
    second = _run(_UNSTATED, 2, WorkerCategory.OPERAIO)
    third = _run(_UNSTATED, 3, WorkerCategory.OPERAIO)

    assert CONTRACT_LENGTH_UNKNOWN not in {i.code for i in second.issues}
    assert _paid(third)[-1] == Decimal("133.80")
    assert [i.fact for i in third.issues if i.code == CONTRACT_LENGTH_UNKNOWN] == [
        "planned_months"
    ]


@pytest.mark.parametrize("contract", [_SHORT, _UNSTATED], ids=["short", "unstated"])
def test_an_exempt_event_is_paid_in_full(contract: FixedTerm) -> None:
    """Comma IV: a hospital stay or a life-saving therapy has always 100%."""
    result = _run(contract, 3, WorkerCategory.OPERAIO, exempt=True)

    assert _paid(result)[-1] == Decimal("202.73")
    assert CONTRACT_LENGTH_UNKNOWN not in {i.code for i in result.issues}
