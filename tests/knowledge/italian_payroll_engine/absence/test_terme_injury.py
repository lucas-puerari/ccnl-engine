"""Aziende termali: a workplace injury integrated to 100% of the net pay.

Art. 46 c. III (PDF pp. 55-56): the day of the injury at full pay, then the
employer integrates what the worker receives to the net pay of a worked day
until INAIL stops paying. The INAIL daily pay holds a twelfth for each
of the two extra months: 1,464.11 / 173.33 x 40 / 6 x 14 / 12 = 65.6985.
Operaio level 5, injured on 12 January 2026:

- to 21 January, INAIL pays directly from the fourth day; the three waiting
  days stay at 100% (carenza 202.73). Six days at 60% are 236.51, which stand
  for 236.51 / 0.902433 = 262.08: four days of pay, 270.31, less it are 8.23;
- to 10 February, the same injury goes on without a new carenza: ten days are
  394.19, seven days of pay 473.03 less 394.19 / 0.902433 are 36.22.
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
from italian_payroll_engine.events import WorkInjuryEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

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

    assert _injury(result) == (Decimal("202.73"), Decimal("236.51"), Decimal("8.23"))


@pytest.mark.census("aziende-termali-federterme")
def test_an_injury_into_february_goes_on_without_a_new_carenza() -> None:
    """February integrates its INAIL days, paid directly, and no carenza."""
    injury = WorkInjuryEvent(date(2026, 1, 12), date(2026, 2, 10))
    january = _run(1, injury)
    february = _run(2, injury, january.closing_state)

    assert _injury(february) == (Decimal("0.00"), Decimal("394.19"), Decimal("36.22"))
