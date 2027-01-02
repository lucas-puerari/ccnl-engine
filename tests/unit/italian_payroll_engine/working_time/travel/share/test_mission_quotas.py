"""The whole quotas of the diaria the hours of a mission count (Energia art. 42).

None up to 12 hours, one up to 36, one more each 24 begun; 1.5 for one quota
past 15 hours without an overnight stay; at least the nights; one more on
part of a day off.  Each rule is read only when the CCNL has it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.share.models import MissionQuotas
from italian_payroll_engine.working_time.travel.share.rules import mission_quotas

_PLAIN = MissionQuotas(from_hours=Decimal(12))
_ENERGIA = MissionQuotas(
    from_hours=Decimal(12),
    long_day_hours=Decimal(15),
    long_day_quotas=Decimal("1.5"),
    nights_floor=True,
    rest_day_quota=True,
)


def _event(hours: str | None, **facts: object) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        mission_hours=None if hours is None else Decimal(hours),
        **facts,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(
    ("hours", "quotas"),
    [("12", "0"), ("12.5", "1"), ("36", "1"), ("36.5", "2"), ("60", "2"), ("61", "3")],
)
def test_one_quota_for_each_24_hours_begun_past_12(hours: str, quotas: str) -> None:
    """Without the other rules the event need state only the hours."""
    assert mission_quotas(_event(hours), _PLAIN) == Decimal(quotas)


@pytest.mark.parametrize(
    ("hours", "facts", "quotas"),
    [
        ("15", {"overnight": False, "rest_day_part": False}, "1"),
        ("16", {"overnight": False, "rest_day_part": False}, "1.5"),
        ("16", {"overnight": True, "mission_days": 2, "rest_day_part": False}, "1"),
        ("40", {"overnight": False, "rest_day_part": False}, "2"),
        ("20", {"overnight": True, "mission_days": 4, "rest_day_part": False}, "3"),
        ("10", {"overnight": False, "rest_day_part": True}, "1"),
        ("16", {"overnight": False, "rest_day_part": True}, "2.5"),
    ],
    ids=["15h", "16h", "16h-night", "40h", "three-nights", "day-off", "16h-day-off"],
)
def test_the_energia_rules(hours: str, facts: dict[str, object], quotas: str) -> None:
    """The long day, the nights and the day off on the hours of the mission."""
    assert mission_quotas(_event(hours, **facts), _ENERGIA) == Decimal(quotas)


@pytest.mark.parametrize(
    ("facts", "named"),
    [
        ({}, "the hours of the whole mission"),
        (
            {"hours": "20", "rest_day_part": False},
            "whether the mission has an overnight stay",
        ),
        (
            {"hours": "20", "overnight": True, "rest_day_part": False},
            "the calendar days of the mission",
        ),
        ({"hours": "20", "overnight": False}, "whether it covers part of a day off"),
    ],
    ids=["hours", "overnight", "mission-days", "rest-day"],
)
def test_a_fact_the_rules_read_must_be_stated(
    facts: dict[str, object], named: str
) -> None:
    """Each fact a rule of the CCNL reads is required.

    The facts are copied: the parameters are shared by every run of the
    test in one process, as the mutation campaign runs it.
    """
    facts = dict(facts)
    hours = facts.pop("hours", None)
    with pytest.raises(MissingRuleError) as raised:
        mission_quotas(_event(hours, **facts), _ENERGIA)  # type: ignore[arg-type]
    assert raised.value.detail == (
        f"the CCNL diaria depends on {named}, and the event does not state it"
    )
    assert "Pass TravelAllowanceEvent." in (raised.value.remediation or "")
