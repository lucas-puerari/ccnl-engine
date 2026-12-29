"""Pubblici esercizi FIPE arts. 124, 126, 130 and 132, the hourly supplements.

2018 text, unchanged by the 2024 renewal.  Level IV in April 2026: 1,652.69
over 172 (art. 160), 9.6087 an hour.

- art. 124: night hours from 24 to 6 "maggiorata del 25 per cento";
- art. 126: overtime "maggiorata del 30 per cento se diurno o 60 per cento
  se notturno";
- art. 130: "dieci per cento della quota oraria della paga base e della
  contingenza" for each ordinary Sunday hour of a worker resting on
  another day;
- art. 132: "oltre alla normale retribuzione giornaliera, la retribuzione
  per le ore di servizio effettivamente prestate, con la maggiorazione del
  20 percento": the hours paid apart, and the 20% on them.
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
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.working_time.inputs import HolidayWorkKind

_HIRED = date(2025, 1, 1)
_HOUR = Decimal("1652.69") / 172


def _posted(event: WorkEvent) -> list[Decimal]:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 4),
            payment_date=date(2026, 4, 27),
            employment=Employment(
                ccnl_id="pubblici-esercizi-fipe-angem",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=(event,)),
        )
    )
    return [
        e.amount
        for e in sorted(result.ledger_entries, key=lambda e: e.entry_id)
        if e.entry_id.startswith("cash_2026-04-regular_evt0")
    ]


def _cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"))


@pytest.mark.census("pubblici-esercizi-fipe-angem")
@pytest.mark.parametrize(
    ("event", "rates"),
    [
        (NightShiftEvent(event_date=date(2026, 4, 8), hours=Decimal(6)), ["0.25"]),
        (
            OvertimeEvent(
                date(2026, 4, 8), Decimal(2), None, kind=OvertimeKind.WEEKDAY
            ),
            ["1.30"],
        ),
        (
            OvertimeEvent(date(2026, 4, 8), Decimal(2), None, kind=OvertimeKind.NIGHT),
            ["1.60"],
        ),
        (
            HolidayWorkEvent(
                event_date=date(2026, 4, 26),
                hours=Decimal(8),
                kind=HolidayWorkKind.SUNDAY,
            ),
            ["0.10"],
        ),
        (
            HolidayWorkEvent(event_date=date(2026, 4, 25), hours=Decimal(8)),
            ["0.20", "1"],
        ),
    ],
    ids=["night", "overtime", "night-overtime", "sunday", "holiday"],
)
def test_the_supplements_of_the_text(event: WorkEvent, rates: list[str]) -> None:
    """Each event at the hourly pay times its rate; the holiday hours apart."""
    hours = getattr(event, "hours", None) or Decimal(0)

    assert _posted(event) == [_cents(hours * _HOUR * Decimal(r)) for r in rates]
