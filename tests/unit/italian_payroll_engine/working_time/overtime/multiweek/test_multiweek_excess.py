"""The multi-week hours from the 81st: Federmeccanica art. 5, 8 points more.

"Ciascuna delle suddette maggiorazioni, a partire dalla 81esima ora, saranno
elevate nella misura onnicomprensiva dell'8%" (renewal of 22 November 2025,
p. 32), read as 8 points: 15% to 23%.  D1, hourly 10.0695, 10 hours.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.event.facade import OvertimeEvent, OvertimeKind
from italian_payroll_engine.working_time.overtime.models import CCNLOvertimeBands
from italian_payroll_engine.working_time.overtime.multiweek.rules import (
    MULTIWEEK_UNKNOWN,
    with_multiweek_premium,
)

_SLUG = "metalmeccanico-federmeccanica"
_DAY = date(2026, 3, 10)


def _event(
    before: Decimal | None,
    kind: OvertimeKind = OvertimeKind.MULTIWEEK,
    multiplier: Decimal | None = None,
) -> OvertimeEvent:
    return OvertimeEvent(
        _DAY,
        hours=Decimal(10),
        kind=kind,
        multiweek_hours_before=before,
        multiplier=multiplier,
    )


def test_a_ccnl_without_the_clause_pays_no_excess() -> None:
    """Bands without the clause leave the multi-week event as paid."""
    event = _event(Decimal(100))
    paid = _event(Decimal(100), multiplier=Decimal("0.15"))
    assert with_multiweek_premium(event, paid, CCNLOvertimeBands()) == (
        paid,
        None,
        None,
    )


def test_before_the_renewal_there_is_no_excess() -> None:
    """The clause is in force from 22 November 2025."""
    bands = CCNLOvertimeBands.of(load_ccnl(_SLUG), 2025, "D1")
    early = OvertimeEvent(
        date(2025, 11, 21), hours=Decimal(10), kind=OvertimeKind.MULTIWEEK
    )
    paid = OvertimeEvent(
        early.event_date, hours=Decimal(10), kind=early.kind, multiplier=Decimal("0.15")
    )
    assert with_multiweek_premium(early, paid, bands) == (paid, None, None)


@pytest.mark.parametrize(
    ("before", "past", "multiplier", "gross"),
    [
        pytest.param(70, 0, "1.15", "115.00", id="ends-at-threshold"),
        pytest.param(75, 5, "1.19", "119.00", id="crosses-threshold"),
        pytest.param(90, 10, "1.23", "123.00", id="starts-past-threshold"),
    ],
)
def test_the_decision_of_the_excess_cites_the_clause(
    before: int, past: int, multiplier: str, gross: str
) -> None:
    """The capability, the hours of the event and the source of the 8 points."""
    rules = load_ccnl(_SLUG).work_rules
    assert rules is not None
    assert rules.time_supplements is not None
    excess = rules.time_supplements.multiweek_excess
    assert excess is not None
    bands = CCNLOvertimeBands(multiweek_excess=excess, ruleset="sample")
    event = _event(Decimal(before))
    paid = replace(event, hourly_rate=Decimal(10), multiplier=Decimal("1.15"))

    result, decision, issue = with_multiweek_premium(event, paid, bands)

    # Ten hours at €10 * 1.15 give €115. Each hour past 80 adds €0.80;
    # spread over the event, five such hours add 0.08 * 5 / 10 = 0.04.
    assert result.multiplier == Decimal(multiplier)
    assert issue is None
    assert decision is not None
    assert decision.capability == "overtime"
    assert decision.inputs["hours"] == Decimal(10)
    assert decision.inputs["hours_before"] == Decimal(before)
    assert decision.inputs["threshold_hours"] == Decimal(80)
    assert decision.inputs["hours_past_threshold"] == Decimal(past)
    assert decision.inputs["rate"] == Decimal("0.08")
    assert decision.status is CalculationStatus.FINAL
    assert decision.amount == Decimal(gross)
    assert excess.provenance.location is not None
    assert decision.source == excess.provenance.location


@pytest.mark.parametrize(
    ("kind", "before", "explicit"),
    [
        pytest.param(OvertimeKind.MULTIWEEK, 90, "1.30", id="caller-multiplier"),
        pytest.param(OvertimeKind.WEEKDAY, None, None, id="ordinary-overtime"),
    ],
)
def test_multiweek_clause_leaves_other_multipliers_unchanged(
    kind: OvertimeKind, before: int | None, explicit: str | None
) -> None:
    """Only a derived multiplier for a multi-week band takes the premium."""
    bands = CCNLOvertimeBands.of(load_ccnl(_SLUG), 2026, "D1")
    event = _event(
        None if before is None else Decimal(before),
        kind=kind,
        multiplier=None if explicit is None else Decimal(explicit),
    )
    paid = replace(
        event,
        hourly_rate=Decimal(10),
        multiplier=Decimal("1.25") if explicit is None else Decimal(explicit),
    )

    assert with_multiweek_premium(event, paid, bands) == (paid, None, None)


def test_without_the_earlier_hours_the_excess_is_left_unpaid_and_flagged() -> None:
    """The 81st hour cannot be placed: the event as paid, and the missing fact."""
    bands = CCNLOvertimeBands.of(load_ccnl(_SLUG), 2026, "D1")
    event = _event(None)
    paid = _event(None, multiplier=Decimal("0.15"))

    result, decision, issue = with_multiweek_premium(event, paid, bands)

    assert (result, decision) == (paid, None)
    assert issue is not None
    assert (issue.code, issue.fact) == (MULTIWEEK_UNKNOWN, "multiweek_hours_before")
    assert (issue.status, issue.blocks) == (CalculationStatus.INCOMPLETE, True)
