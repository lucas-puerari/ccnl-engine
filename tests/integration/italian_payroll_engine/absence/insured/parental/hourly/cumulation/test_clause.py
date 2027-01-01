"""The CCNL rule on the parental leave by the hour.

INPS circ. 152/2015 par. 2.1: the general criterion of art. 32 c. 1-ter
D.Lgs. 151/2001 applies "in assenza di una contrattazione collettiva che
disciplini compiutamente il congedo parentale su base oraria", and with it
the leave by the hour "non può essere fruito nei medesimi giorni in cui il
genitore fruisce di riposi giornalieri per allattamento".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.parental.hourly import handlers
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    LeaveHours,
    NursingRestEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.integration.italian_payroll_engine.absence.insured.parental.hourly.test_handlers import (  # noqa: E501
    _BORN,
    _leave,
)
from tests.integration.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
_COMMERCIO = ("commercio-confcommercio", "4")
_UNRECORDED = ("tessile-pmi-uniontessile", "5")
_CRITERION_NOTICE = "parental_hourly_general_criterion"


@pytest.mark.census("commercio-confcommercio")
def test_a_silent_ccnl_applies_the_criterion() -> None:
    """Commercio sets no hourly rule: the limitation does not concern it."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.parental_hourly is not None
    assert work.parental_hourly.day_hours is None
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    assert _CRITERION_NOTICE not in {issue.code for issue in result.issues}


@pytest.mark.census("commercio-confcommercio")
def test_no_hourly_leave_on_a_day_of_nursing_rest() -> None:
    """Under the criterion a day holding both is rejected."""
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    with pytest.raises(InvalidInputError, match="nursing rest"):
        _run(leave, rests, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])


@pytest.mark.parametrize(
    ("agreement", "ccnl"),
    [
        (None, _COMMERCIO),
        (True, _COMMERCIO),
        (False, _UNRECORDED),
    ],
    ids=["agreement-unknown", "local-agreement", "ccnl-unrecorded"],
)
def test_the_check_needs_the_criterion(
    agreement: bool | None, ccnl: tuple[str, str]
) -> None:
    """An agreement that may allow it, or an unrecorded CCNL: not rejected."""
    leave = replace(_leave(2, 3), local_hourly_agreement=agreement)
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 9), Decimal(2)),), _BORN)
    other_day = _run(leave, rests, ccnl_id=ccnl[0], level_code=ccnl[1])
    assert other_day.period_gross > 0
    same = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    assert _run(leave, same, ccnl_id=ccnl[0], level_code=ccnl[1]).period_gross > 0


@pytest.mark.census("commercio-confcommercio")
def test_the_run_makes_the_days_with_the_ccnl_hours(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Six hours a day of leave: four hours on 2 and 3 March, then 4 on the 4th."""
    monkeypatch.setattr(handlers, "_day_hours", lambda *_: Decimal(6))
    leave = replace(_leave(2, 3, 4), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    (item,) = (i for i in result.pay_items if i.kind == "maternity_item")
    assert item.absence_days == 2
    assert _CRITERION_NOTICE not in {issue.code for issue in result.issues}


def test_the_run_surfaces_the_unrecorded_rule(monkeypatch: pytest.MonkeyPatch) -> None:
    """The notice from the hourly handler reaches the result without blocking."""

    def without_hourly_rule(_repo: BundledKnowledgeRepository, slug: str) -> CCNL:
        ccnl = load_ccnl(slug)
        assert ccnl.work_rules is not None
        work = ccnl.work_rules.model_copy(update={"parental_hourly": None})
        return ccnl.model_copy(update={"work_rules": work})

    monkeypatch.setattr(BundledKnowledgeRepository, "load_ccnl", without_hourly_rule)
    leave = replace(_leave(2, 3), local_hourly_agreement=False)
    result = _run(leave, ccnl_id=_COMMERCIO[0], level_code=_COMMERCIO[1])
    (notice,) = (i for i in result.issues if i.code == _CRITERION_NOTICE)
    assert not notice.blocks


def test_an_aran_ccnl_makes_the_days_with_its_six_hours() -> None:
    """Università: 6 hours from 19 January 2024; 4 + 4 + 4 are 2 days, 4 + 4 none."""
    ccnl, level = "universita-aran", "COLLABORATORE"

    result = _run(_leave(2, 3, 4), ccnl_id=ccnl, level_code=level)

    (decision,) = (d for d in result.decisions if d.capability == "parental_leave")
    # Twelve hours of days of 8 are 1.5 daily quotas of 2,132.25 / 30, paid 80%.
    assert decision.reason_code == "public_employer_pays"
    assert decision.inputs["deduction"] == Decimal("106.61")
    assert decision.amount == Decimal("85.29")
    with pytest.raises(InvalidInputError, match="whole days of leave of 6 hours"):
        _run(_leave(2, 3), ccnl_id=ccnl, level_code=level)


def test_federmeccanica_takes_blocks_of_two_hours() -> None:
    """Blocks of 2 hours, art. 5: four of them on an 8-hour day are one day."""
    leave = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(2)) for d in (2, 3, 4, 5)),
        _BORN,
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        protection_ended_on=date(2025, 9, 1),
        local_hourly_agreement=False,
    )
    rests = NursingRestEvent((LeaveHours(date(2026, 3, 3), Decimal(2)),), _BORN)
    result = _run(leave, rests)
    (item,) = (
        i
        for i in result.pay_items
        if i.kind == "maternity_item" and "evt0" in i.item_id
    )
    assert item.absence_days == 1
