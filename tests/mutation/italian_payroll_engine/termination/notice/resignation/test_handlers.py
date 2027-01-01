"""The award of a resignation for just cause and what it asks."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.resignation.handlers import (
    add_resignation_award,
    retirement_issues,
)
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def test_an_unknown_hire_names_the_seniority_and_pays_nothing() -> None:
    """The months of the award come from the actual service."""
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.just_cause_resignation is not None
    effect = EventEffect()

    add_resignation_award(
        effect,
        work.notice.just_cause_resignation,
        _terms(hired_on=None),
        date(2026, 3, 10),
        cast("_EventHandlerCtx", None),
    )

    assert [(i.code, i.fact) for i in effect.issues] == [
        ("resignation_actual_service_unknown", "seniority")
    ]
    assert [i.message for i in effect.issues] == ["State the start of actual service."]
    assert effect.items == []


def test_unstated_retirement_conditions_are_read_as_not_met() -> None:
    """The notice says what is supposed and which field changes it."""
    (issue,) = retirement_issues(NoticeIndemnityEvent(date(2026, 3, 10)))

    assert issue.message == (
        "the award of a resignation for just cause supposes a worker who "
        "does not meet the conditions for a pension; if they are met, state "
        "NoticeIndemnityEvent.retirement_conditions_met: the notice of the "
        "retirement is due in its place"
    )
