"""Calzaturiero art. 30, 34 and 58 B: hour premiums and the disabled comporto.

CCNL 2024, art. 34 (PDF pp. 87 and 88): "Lavoro straordinario 27%", "Lavoro
notturno 35%", "Lavoro notturno a turno 30%", "Lavoro notturno nel regime 6
x 6 38%"; art. 30 (p. 85): shift hours "maggiorazione pari all'1,05%".
Art. 58 B (p. 105): "Il periodo di conservazione del posto di 13 mesi è pari
a 394 giorni di calendario [...] pari a 455 giorni di calendario per i
lavoratori con disabilità certificata".

Level 4, March 2026: 1,930.50 / 169 = 11.4231 an hour, 91.3846 for 8 hours.
The 6 x 6 turns work 36 hours at the same pay (art. 30, p. 85) and divide by
156 (art. 44, p. 96): 99.00 for 8 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.events import (
    NightShiftEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
    SicknessEpisode,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("calzaturiero-assocalzaturifici")

_DAY = date(2026, 3, 10)
_EIGHT = Decimal(8)
_SIX_BY_SIX = frozenset({"turni_6x6"})
_NIGHT_SHIFT = ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT)


def _run(
    event: WorkEvent,
    month: int = 3,
    roles: frozenset[str] = frozenset(),
    *,
    state_week: bool = True,
) -> PeriodResult:
    """Run the month with the given roles and event.

    Returns:
        The payslip, optionally without the 6x6 weekly hours fact.
    """
    hired = date(2025, 1, 1)
    week = WeeklyHours(Decimal(36)) if state_week and roles == _SIX_BY_SIX else None
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="calzaturiero-assocalzaturifici",
                level_code="4",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=roles,
                weekly_hours=week,
                full_time_weekly_hours=week,
            ),
            employer=EMPLOYER,
            facts=PeriodFacts(events=(event,)),
        )
    )


@pytest.mark.parametrize(
    ("event", "roles", "pay"),
    [
        (NightShiftEvent(_DAY, hours=_EIGHT), frozenset(), "31.98"),
        (_NIGHT_SHIFT, frozenset(), "27.42"),
        (_NIGHT_SHIFT, _SIX_BY_SIX, "37.62"),
        (
            ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.DAY),
            frozenset(),
            "0.96",
        ),
        (
            OvertimeEvent(_DAY, Decimal(4), weekly_hours_before=Decimal(40)),
            frozenset(),
            "58.03",
        ),
    ],
    ids=["night", "night-shift", "night-6x6", "day-shift", "overtime"],
)
def test_the_premium_of_the_hours_at_level_4(
    event: WorkEvent, roles: frozenset[str], pay: str
) -> None:
    """The share of the 8 hours, or 4 overtime hours x 11.4231 x 1.27."""
    items = [
        i.amount for i in _run(event, roles=roles).pay_items if "_evt0" in i.item_id
    ]

    assert sum(items, Decimal(0)) == Decimal(pay)


def test_the_six_by_six_role_uses_156_without_stated_weekly_hours() -> None:
    """Arts. 34 and 44: level 4, 1,930.50 / 156 x 8 x 38% = 37.62."""
    result = _run(_NIGHT_SHIFT, roles=_SIX_BY_SIX, state_week=False)

    assert [i.amount for i in result.pay_items if "_evt0" in i.item_id] == [
        Decimal("37.62")
    ]


@pytest.mark.parametrize(
    ("month", "roles", "first_day_past"),
    [
        (1, frozenset(), "2026-01-30..2026-01-31:beyond_comporto:index=395"),
        (3, frozenset({"certified_disability"}), None),
        (
            4,
            frozenset({"certified_disability"}),
            "2026-04-01..2026-04-30:beyond_comporto:index=456",
        ),
    ],
    ids=["ordinary-day-395", "disabled-to-day-455", "disabled-day-456"],
)
def test_the_comporto_of_a_certified_disability(
    month: int, roles: frozenset[str], first_day_past: str | None
) -> None:
    """One illness from 1 January 2025: day 394 or day 455 is the last."""
    episode = SicknessEpisode("a", date(2025, 1, 1), date(2026, 6, 30))
    result = _run(episode, month=month, roles=roles)
    past = [d for d in result.decisions if d.reason_code == "sickness_beyond_comporto"]

    if first_day_past is None:
        assert past == []
    else:
        assert first_day_past in str(past[0].inputs["segments"])
