"""The award of a resignation for just cause without the hire date."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice.resignation.handlers import (
    add_resignation_award,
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
    assert effect.items == []
