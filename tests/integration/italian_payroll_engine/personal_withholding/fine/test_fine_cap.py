"""The CCNL cap of a fine below the four hours of the law.

Commercio, protocollo operatori di vendita: 10% of a day of pay for an
unjustified absence (art. 7 a), half a day for the other fines (art. 22 point
3).  OV1 in January 2026: 1,719.11 a month over 26 = 66.1196 a day; half
33.06, 10% 6.61; four hours 1,719.11 x 4 / 168 = 40.93.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import DisciplinaryFineEvent
from italian_payroll_engine.inputs import Permanent, WeeklyHours
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import (
        CalculationDecision,
        CalculationIssue,
    )
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("commercio-confcommercio")

_DAY = date(2026, 1, 15)
_FEATURE = "disciplinary_fine"
_ABOVE = "disciplinary_fine_above_cap"
_UNSTATED = "disciplinary_fine_reason_unstated"
_PART_TIME = "disciplinary_fine_part_time_day"


def _fine(amount: str, absence: bool | None = None) -> DisciplinaryFineEvent:
    return DisciplinaryFineEvent(_DAY, Decimal(amount), absence)


def _run(
    fine: DisciplinaryFineEvent, weekly_hours: WeeklyHours | None = None
) -> PeriodResult:
    employment = Employment(
        ccnl_id="commercio-confcommercio",
        level_code="OV1",
        seniority=new_hire(),
        contract_type=Permanent(),
        weekly_hours=weekly_hours,
        full_time_weekly_hours=None
        if weekly_hours is None
        else WeeklyHours(Decimal(40)),
    )
    return regular_period(employment=employment, events=(fine,))


def _decision(result: PeriodResult) -> CalculationDecision:
    (decision,) = (d for d in result.decisions if d.capability == _FEATURE)
    return decision


def _issues(result: PeriodResult) -> dict[str, CalculationIssue]:
    return {i.code: i for i in result.issues if i.capability == _FEATURE}


@pytest.mark.parametrize(
    ("amount", "absence", "withheld", "share", "codes"),
    [
        ("33.06", False, "33.06", "0.5", set()),
        ("33.07", False, "33.06", "0.5", {_ABOVE}),
        ("6.61", True, "6.61", "0.1", set()),
        ("6.62", True, "6.61", "0.1", {_ABOVE}),
        ("6.61", None, "6.61", "0.5", set()),
        ("6.62", None, "6.62", "0.5", {_UNSTATED}),
        ("50.00", None, "33.06", "0.5", {_UNSTATED, _ABOVE}),
    ],
)
def test_the_cap_follows_the_reason(
    amount: str, absence: bool | None, withheld: str, share: str, codes: set[str]
) -> None:
    """Half a day, a tenth for an absence, half with a notice when unstated."""
    result = _run(_fine(amount, absence))
    decision = _decision(result)

    assert decision.amount == Decimal(withheld)
    assert decision.inputs == {
        "fine": Decimal(amount),
        "withheld": Decimal(withheld),
        "cap_hours": Decimal(4),
        "cap": Decimal("40.93"),
        "ccnl_cap_share": Decimal(share),
        "ccnl_cap": Decimal("6.61" if absence else "33.06"),
    }
    assert set(_issues(result)) == codes


def test_the_decision_cites_the_clause_of_the_cap() -> None:
    """Art. 7 a) at p. 495 for an absence, art. 22 at p. 505 otherwise."""
    pages = []
    for absence in (True, False):
        source = _decision(_run(_fine("5.00", absence))).source
        assert source is not None
        pages.append(source.page)
    assert pages == ["495", "505"]


def test_the_notices_say_what_is_missing() -> None:
    """The unstated reason names its fact; the excess names the CCNL cap."""
    issues = _issues(_run(_fine("50.00")))

    unstated = issues[_UNSTATED]
    assert unstated.fact == "unjustified_absence"
    assert unstated.blocks is False
    assert unstated.status is CalculationStatus.PROVISIONAL
    assert unstated.cause is IssueCause.FACT
    assert unstated.message == (
        "the CCNL caps the fine for an unjustified absence at 10% of a day of "
        "pay, 6.61, and the event does not say whether the fine of 50.00 is one: "
        "state DisciplinaryFineEvent.unjustified_absence"
    )
    assert issues[_ABOVE].fact is None
    assert issues[_ABOVE].cause is IssueCause.CONDITION
    assert issues[_ABOVE].message == (
        "the fine of 50.00 exceeds 50% of a day of pay, 33.06 (CCNL): 33.06 is "
        "withheld and 16.94 is not"
    )


def test_a_part_time_worker_is_capped_at_the_full_time_day() -> None:
    """6.61, a ceiling: a notice says the cap of the shorter day may be lower."""
    result = _run(_fine("5.00", absence=True), weekly_hours=WeeklyHours(Decimal(20)))
    above = _run(_fine("50.00"), weekly_hours=WeeklyHours(Decimal(20)))
    issues = _issues(result)

    assert _decision(result).amount == Decimal("5.00")
    assert _decision(above).amount == Decimal("33.06")
    assert set(issues) == {_PART_TIME}
    assert set(_issues(above)) == {_PART_TIME, _UNSTATED, _ABOVE}
    assert issues[_PART_TIME].message == (
        "the CCNL cap of 6.61 is measured on a full-time day of pay: the day of "
        "the part-time worker may be shorter and its cap lower"
    )
