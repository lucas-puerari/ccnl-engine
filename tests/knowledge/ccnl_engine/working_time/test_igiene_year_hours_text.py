"""Igiene ambientale art. 19 c. 3: the hours of the year read from the closed runs.

"straordinario diurno feriale: 13% sulle prime 75 ore annue; 20% sulle ulteriori
75 ore annue; 33% sulle ore annue eccedenti".

By hand, level C1 without seniority from January 2026: 2,148.77 / 169 = 12.71461
an hour.  40 hours in January and 30 in February are 70 of the year.  In March 10
hours: 5 at 13% and 5 at 20%, 11.65 x 12.71461 = 148.13.  In two events of 5, the
second starts from 75: 5 x 1.13 and 5 x 1.20, 71.84 and 76.29.  80 hours from
zero are 75 x 1.13 + 5 x 1.20 = 90.75: 1,153.85, and 1,106.15 in January, whose
minimum is 2,059.93.
"""

from __future__ import annotations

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
from ccnl_engine.balance.competence.month.models import ExtraHours
from ccnl_engine.events import OvertimeEvent
from ccnl_engine.inputs import EmploymentPeriod, Permanent
from ccnl_engine.working_time.inputs import OvertimeKind
from tests.knowledge.ccnl_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from ccnl_engine import PeriodResult
    from ccnl_engine.balance.models import PeriodState

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_ENGINE = PayrollEngine.bundled()
_NOT_APPLIED = "overtime_tier_not_applied"
_CODE = "year_hours_from_closed_months"


def _run(
    run: PayrollRun,
    opening: PeriodState,
    *events: OvertimeEvent,
    hired: date = date(2020, 1, 1),
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=run,
            payment_date=date(run.year, run.month, 27),
            employment=Employment(
                ccnl_id="igiene-ambientale-utilitalia",
                level_code="C1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
            ),
            employer=EmployerProfile(headcount=Headcount(50)),
            facts=PeriodFacts(events=events),
            opening_state=opening,
        )
    )


def _hours(
    month: int, hours: int, kind: OvertimeKind = OvertimeKind.WEEKDAY, day: int = 10
) -> OvertimeEvent:
    return OvertimeEvent(date(2026, month, day), Decimal(hours), kind=kind)


def _paid(result: PeriodResult) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == "overtime_earning"]


def _codes(result: PeriodResult) -> set[str]:
    return {issue.code for issue in result.issues}


def _february_closed() -> PeriodState:
    january = _run(PayrollRun.regular(2026, 1), fresh_tax_year(), _hours(1, 40))
    return _run(
        PayrollRun.regular(2026, 2),
        january.closing_state,
        _hours(2, 30),
        _hours(2, 8, OvertimeKind.NIGHT, day=11),
    ).closing_state


def test_the_closed_months_place_the_hours_among_the_tiers() -> None:
    """70 hours of weekday overtime before March; the 8 at night stay apart."""
    opening = _february_closed()
    assert [m.extra_hours for m in opening.accrual.closed_months] == [
        ExtraHours(overtime=Decimal(40), weekday=Decimal(40)),
        ExtraHours(overtime=Decimal(38), weekday=Decimal(30)),
    ]
    march = _run(PayrollRun.regular(2026, 3), opening, _hours(3, 10))
    assert _paid(march) == [Decimal("148.13")]
    assert _NOT_APPLIED not in _codes(march)
    (counted,) = (d for d in march.decisions if d.reason_code == _CODE)
    assert counted.inputs == {
        "first_month": "2026-01",
        "last_month": "2026-02",
        "overtime": Decimal(78),
        "weekday": Decimal(70),
        "supplementary": Decimal(0),
        "elastic": Decimal(0),
    }


def test_the_events_of_the_run_count_in_the_order_of_their_days() -> None:
    """The later event, sent first, starts from the 75th hour."""
    march = _run(
        PayrollRun.regular(2026, 3),
        _february_closed(),
        _hours(3, 5, day=20),
        _hours(3, 5, day=10),
    )
    assert _paid(march) == [Decimal("76.29"), Decimal("71.84")]


def test_january_and_the_month_of_the_hire_start_from_zero() -> None:
    """80 hours: 75 at 13% and 5 at 20%, no notice and no decision."""
    january = _run(PayrollRun.regular(2026, 1), fresh_tax_year(), _hours(1, 80))
    hired = _run(
        PayrollRun.regular(2026, 3),
        fresh_tax_year(),
        _hours(3, 80),
        hired=date(2026, 3, 1),
    )
    for result, paid in ((january, "1106.15"), (hired, "1153.85")):
        assert _paid(result) == [Decimal(paid)]
        assert _NOT_APPLIED not in _codes(result)
        assert not [d for d in result.decisions if d.reason_code == _CODE]


def test_a_year_begun_elsewhere_keeps_the_first_tier_and_the_notice() -> None:
    """March without January and February: nothing is counted."""
    march = _run(PayrollRun.regular(2026, 3), fresh_tax_year(), _hours(3, 10))
    assert _paid(march) == [Decimal("143.68")]
    assert _NOT_APPLIED in _codes(march)


def test_a_new_year_starts_from_zero() -> None:
    """The months of 2026 are left out of the state of January 2027."""
    december = _run(
        PayrollRun.regular(2026, 12),
        fresh_tax_year(),
        _hours(12, 80),
        hired=date(2026, 12, 1),
    ).closing_state
    thirteenth = _run(
        PayrollRun.thirteenth(2026, 12), december, hired=date(2026, 12, 1)
    ).closing_state
    assert thirteenth.accrual.closed_months == december.accrual.closed_months
    january = _run(PayrollRun.regular(2027, 1), _ENGINE.close_tax_year(thirteenth))
    assert [m.month for m in january.closing_state.accrual.closed_months] == [
        date(2027, 1, 1)
    ]
