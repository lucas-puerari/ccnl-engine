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

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import ContributableHours, Permanent, WeeklyHours
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("impianti-sportivi-sport")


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


def test_only_the_second_tier_has_a_weekly_threshold() -> None:
    """Art. 83: 15% on the overtime, 20% past the 48th hour of the week."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    thresholds = {
        band.code: band.hour_threshold_per_week
        for band in rules.time_supplements.overtime_bands
    }
    assert thresholds == {
        "OT_DIURNO": None,
        "OT_DIURNO_OLTRE_48": 48,
        "OT_FESTIVO": None,
        "OT_NOTTURNO": None,
        "OT_NOTTURNO_TURNO": None,
        "OT_NOTTURNO_TURNO_OLTRE_48": 48,
    }


@pytest.mark.parametrize(
    ("in_shift", "before", "expected"),
    [
        (False, Decimal(24), Decimal(30)),
        (True, Decimal(40), Decimal(23)),
        (True, Decimal(48), Decimal(24)),
    ],
)
def test_the_night_overtime_of_a_turnista_takes_the_general_rates(
    in_shift: bool | None, before: Decimal, expected: Decimal
) -> None:
    """Art. 83: no 50% in 'turni regolari di servizio', 15% then 20%.

    2 hours at EUR 10: 30 at 50% outside shifts (the unstated status is the
    night row of ``test_short_week_overtime_is_paid``);
    in regular shifts 23 at 15% from the 41st weekly hour, 24 at 20% past
    the 48th.
    """
    event = OvertimeEvent(
        _REPUBLIC_DAY,
        Decimal(2),
        Decimal(10),
        kind=OvertimeKind.NIGHT,
        weekly_hours_before=before,
        in_periodic_shift=in_shift,
    )
    assert _overtime_pay(event) == expected


def test_the_night_bands_split_by_the_turnista_status() -> None:
    """The 50% outside regular shifts, the general rates within them."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    night = {
        band.code: (band.shift_workers, band.rate.periods[0].value)
        for band in rules.time_supplements.overtime_bands
        if band.applies_to_kinds == ("night",)
    }
    assert night == {
        "OT_NOTTURNO": (False, Decimal("0.50")),
        "OT_NOTTURNO_TURNO": (True, Decimal("0.15")),
        "OT_NOTTURNO_TURNO_OLTRE_48": (True, Decimal("0.20")),
    }
