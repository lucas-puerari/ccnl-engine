"""Art. 83 holiday and night overtime paid whatever the hours of the week.

Hand oracle, EUR 10 an hour (CCNL dello sport 12 January 2024, PDF p. 76):

- 2 holiday overtime hours after 24 hours of the week: 2 x 10 x 1.30 = 26;
- 2 night overtime hours after 24 hours of the week: 2 x 10 x 1.50 = 30;
- the same hours with the week's hours not stated pay the same.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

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
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.events import OvertimeEvent, OvertimeKind
from ccnl_engine.inputs import ContributableHours, Permanent, WeeklyHours
from tests.knowledge.ccnl_engine.seniority.builders import new_hire

_REPUBLIC_DAY = date(2026, 6, 2)


def _overtime_pay(event: OvertimeEvent) -> Decimal:
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id="impianti-sportivi-sport",
                level_code="VI",
                seniority=new_hire(),
                weekly_hours=WeeklyHours(Decimal(40)),
                full_time_weekly_hours=WeeklyHours(Decimal(40)),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(headcount=Headcount(1)),
            facts=PeriodFacts(
                contributable_hours=ContributableHours(Decimal(160)),
                events=(event,),
            ),
        )
    )
    return sum(
        (item.amount for item in result.pay_items if item.kind == "overtime_earning"),
        Decimal(0),
    )


@pytest.mark.parametrize(
    ("kind", "expected"),
    [(OvertimeKind.HOLIDAY, Decimal(26)), (OvertimeKind.NIGHT, Decimal(30))],
)
@pytest.mark.parametrize("weekly_hours_before", [Decimal(24), None])
def test_short_week_overtime_is_paid(
    kind: OvertimeKind, expected: Decimal, weekly_hours_before: Decimal | None
) -> None:
    """A holiday or night overtime hour before the 41st weekly hour is paid."""
    event = OvertimeEvent(
        _REPUBLIC_DAY,
        Decimal(2),
        Decimal(10),
        kind=kind,
        weekly_hours_before=weekly_hours_before,
    )
    assert _overtime_pay(event) == expected


def test_only_the_weekday_bands_have_a_weekly_threshold() -> None:
    """Art. 83 ties the 15% and 20% alone to the weekly hours."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    thresholds = {
        band.code: band.hour_threshold_per_week
        for band in rules.time_supplements.overtime_bands
    }
    assert thresholds == {
        "OT_DIURNO": 40,
        "OT_DIURNO_OLTRE_48": 48,
        "OT_FESTIVO": None,
        "OT_NOTTURNO": None,
    }
