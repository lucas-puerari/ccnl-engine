"""Art. 83 weekly overtime tiers on a hand-computed sport-facilities week."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    MissingRuleError,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import ContributableHours, Permanent, WeeklyHours
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.policies import resolve_overtime_rate
from italian_payroll_engine.working_time.overtime.tier.rules import (
    TierPosition,
    tier_rate,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire

pytestmark = pytest.mark.census("impianti-sportivi-sport")


def test_week_crossing_48_hours() -> None:
    """After 40h, 8h x EUR 10 x 1.15 + 2h x EUR 10 x 1.20 = EUR 116."""
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year=2026, month=3),
            payment_date=date(2026, 3, 27),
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
                events=(
                    OvertimeEvent(
                        date(2026, 3, 10),
                        Decimal(10),
                        Decimal(10),
                        weekly_hours_before=Decimal(40),
                    ),
                ),
            ),
        )
    )
    assert sum(
        (item.amount for item in result.pay_items if item.kind == "overtime_earning"),
        Decimal(0),
    ) == Decimal(116)
    assert "overtime_tier_not_applied" not in {issue.code for issue in result.issues}


@pytest.mark.parametrize(
    ("kind", "shift"),
    [(OvertimeKind.WEEKDAY, False), (OvertimeKind.NIGHT, True)],
    ids=["day", "night-shift"],
)
def test_the_first_tier_needs_no_week(kind: OvertimeKind, shift: bool) -> None:
    """The overtime starts past the 40th hour: 15%, and the 20% is told."""
    bands = CCNLOvertimeBands.of(load_ccnl("impianti-sportivi-sport"), 2026)
    event = OvertimeEvent(
        date(2026, 3, 10), Decimal(10), kind=kind, in_periodic_shift=shift
    )
    rate = resolve_overtime_rate(event, bands)
    assert rate.multiplier == Decimal("1.15")
    assert [supplement for _, supplement in rate.tiers] == [Decimal("0.20")]


def test_uncovered_weekly_hours_cannot_be_guessed() -> None:
    """Two tiers that start past 40 and 48 hours say nothing of the 40th."""
    rules = load_ccnl("impianti-sportivi-sport").work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    bands = rules.time_supplements.overtime_bands
    matching = []
    for band, start in zip(bands[:2], (40, 48), strict=True):
        value = band.rate.periods[0].value
        assert value is not None
        tier = band.model_copy(update={"hour_threshold_per_week": Decimal(start)})
        matching.append((tier, value))
    event = OvertimeEvent(
        date(2026, 3, 10),
        Decimal(2),
        Decimal(10),
        weekly_hours_before=Decimal(39),
    )
    with pytest.raises(MissingRuleError, match="No overtime band"):
        tier_rate(event, matching, TierPosition(Decimal(39)))
