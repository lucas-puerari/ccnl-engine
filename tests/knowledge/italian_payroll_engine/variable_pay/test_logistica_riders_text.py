"""Logistica, the riders have no trasferta.

Testo unico of 25 September 2025 (PDF 99d743d09249):

- art. 6 (p. 26), letters I and L: "ai quali non spetta l'indennità di
  trasferta di cui all'art. 62 del CCNL";
- art. 62 c. 3 (p. 87): 23.80 a day from 6 to 12 hours away, 43.16 from 18;
- art. 16 c. 1 (p. 40): 0.93 "per ciascuna indennità di trasferta da 18 a 24
  ore": none without a trasferta;
- art. 33 c. 4 (p. 52): the diaria of a transfer is another clause.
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
from italian_payroll_engine.events import TravelAllowanceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

_START = date(2025, 1, 1)
_RIDERS = ("I110", "I116", "L110", "L116", "L119")


def _travel(level: str, hours: int, **stated: Decimal | bool) -> list[str]:
    event = TravelAllowanceEvent(
        event_date=date(2026, 7, 14),
        days=2,
        outside_municipality=True,
        meals_lodging="both",
        hours_away=Decimal(hours),
        night_overlap=False,
        **stated,  # type: ignore[arg-type]
    )
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 7),
            payment_date=date(2026, 7, 31),
            facts=PeriodFacts(events=(event,)),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                roles=frozenset(),
                level_code=level,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_START, None),
                seniority=SeniorityFact.since(_START, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
        )
    )
    return [
        str(i.amount) for i in result.pay_items if i.kind == "travel_allowance_item"
    ]


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
@pytest.mark.parametrize("level", _RIDERS)
@pytest.mark.parametrize("hours", [8, 20])
def test_a_rider_has_no_trasferta(level: str, hours: int) -> None:
    """Art. 6: two days away pay nothing, the night of 20 hours included."""
    assert _travel(level, hours) == ["0.00"]


def test_a_driver_keeps_it() -> None:
    """Arts. 62 and 16: 2 x 23.80, and 2 x (43.16 + 0.93) with the night."""
    assert _travel("G1", 8) == ["47.60"]
    assert _travel("C3", 20) == ["88.18"]


def test_the_amount_of_the_employer_is_paid() -> None:
    """A diaria the employer grants a rider: 2 x 20.00."""
    assert _travel("L116", 8, daily_amount=Decimal(20)) == ["40.00"]


def test_the_transfer_of_a_rider_is_paid() -> None:
    """Art. 33 c. 4: a month of pay, 1,743.91 less the 8.72 of the EDR of 2021."""
    assert _travel("L116", 8, relocation=True) == ["1735.19"]
