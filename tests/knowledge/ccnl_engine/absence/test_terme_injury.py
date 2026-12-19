"""Aziende termali: a workplace injury integrated to 100% of the net pay.

Art. 46 c. III (PDF pp. 55-56): the day of the injury at full pay, then the
employer integrates what the worker receives to the net pay of a worked day
until INAIL stops paying.  Operaio level 5, injured on 12 January 2026:

- to 21 January, INAIL paid directly from the fourth day (202.73), the
  three days it does not pay at 100% (carenza 202.73) and the integration
  of the INAIL days to the net (45.66);
- to 10 February, the same injury goes on: February restarts nothing (no
  carenza) and integrates the INAIL of its days (337.88) by 98.62.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from ccnl_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from ccnl_engine.events import WorkInjuryEvent
from ccnl_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from ccnl_engine.balance.models import PeriodState
    from ccnl_engine.period.results import PeriodResult

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2025, 1, 1)


def _run(
    month: int, event: WorkInjuryEvent, state: PeriodState | None = None
) -> PeriodResult:
    period = PeriodInput(
        run=PayrollRun.regular(2026, month),
        payment_date=date(2026, month, 27),
        employment=Employment(
            ccnl_id="aziende-termali-federterme",
            level_code="5",
            category=WorkerCategory.OPERAIO,
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(_HIRED, None),
            seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
            tfr_treasury_fund=False,
        ),
        employer=EmployerProfile(headcount=Headcount(50)),
        facts=PeriodFacts(events=(event,)),
    )
    return _ENGINE.calculate_period(
        period if state is None else replace(period, opening_state=state)
    )


def _injury(result: PeriodResult) -> tuple[Decimal, ...]:
    (decision,) = (d for d in result.decisions if d.capability == "workplace_injury")
    assert decision.reason_code == "ccnl_treatment_applied"
    return tuple(
        Decimal(str(decision.inputs[k]))
        for k in ("carenza", "indemnity", "integration")
    )


def test_january_pays_the_carenza_and_the_integration() -> None:
    """Carenza at 100% and INAIL integrated to the net."""
    result = _run(1, WorkInjuryEvent(date(2026, 1, 12), date(2026, 1, 21)))

    assert _injury(result) == (Decimal("202.73"), Decimal("202.73"), Decimal("45.66"))


@pytest.mark.census("aziende-termali-federterme")
def test_an_injury_into_february_goes_on_without_a_new_carenza() -> None:
    """February integrates its INAIL days, paid directly, and no carenza."""
    injury = WorkInjuryEvent(date(2026, 1, 12), date(2026, 2, 10))
    january = _run(1, injury)
    february = _run(2, injury, january.closing_state)

    assert _injury(february) == (Decimal("0.00"), Decimal("337.88"), Decimal("98.62"))
