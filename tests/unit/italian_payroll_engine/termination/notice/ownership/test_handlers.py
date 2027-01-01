"""The indemnity of who resigns after a change of ownership: what it records."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.ownership import handlers
from italian_payroll_engine.termination.notice.ownership.models import OwnershipChange
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 9, 10)


def test_the_change_does_not_follow_the_act() -> None:
    """The same day is a change before the act."""
    assert NoticeIndemnityEvent(_ACT, ownership_changed_on=_ACT)
    with pytest.raises(InvalidInputError, match="must not follow") as refused:
        NoticeIndemnityEvent(_ACT, ownership_changed_on=date(2026, 9, 11))
    assert refused.value.field == "NoticeIndemnityEvent.ownership_changed_on"
    with pytest.raises(InvalidInputError):
        NoticeIndemnityEvent(_ACT, ownership_changed_on="2026")  # type: ignore[arg-type]


@pytest.mark.parametrize("wrong", [{"within_days": 0}, {"divisor": 0}])
def test_the_clause_has_days_and_a_part(wrong: dict[str, int]) -> None:
    """Zero is neither."""
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    assert work.notice is not None
    clause = work.notice.ownership_change
    assert clause is not None
    with pytest.raises(ValidationError):
        OwnershipChange.model_validate({**clause.__dict__, **wrong})


def _working_days_terms(category: WorkerCategory) -> NoticeTerms:
    """Ten working days of notice on a five-day week, from the day after.

    Returns:
        The terms of a quadro's clause with a divisor of two, 2,200 a month.
    """
    work = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.ownership_change is not None
    band = NoticeBand(
        levels=("H",),
        causes=(TerminationCause.DISMISSAL,),
        days=10,
        working_days=True,
    )
    clause = work.notice.ownership_change.model_copy(
        update={"category": WorkerCategory.QUADRO, "divisor": Decimal(2)}
    )
    rules = work.notice.model_copy(
        update={
            "bands": (band,),
            "ownership_change": clause,
            "starts": "day_after",
            "starts_from": date(2026, 1, 1),
        }
    )
    return _terms(
        rules=rules,
        level="H",
        category=category,
        hired_on=date(2024, 1, 1),
        ended_on=date(2026, 4, 16),
        seniority=SeniorityFact.since(
            date(2024, 1, 1), SenioritySource.EMPLOYER_RECORDS
        ),
        week_days=5,
        holidays=load_national_holidays(),
        monthly=Decimal(2200),
        yearly_payments=Decimal(12),
    )


def _effect(category: WorkerCategory) -> EventEffect | None:
    """Resign on Thursday 2 April 2026, the employment ending on the 16th.

    Returns:
        The effect of the clause.
    """
    act = date(2026, 4, 2)
    event = NoticeIndemnityEvent(act, ownership_changed_on=date(2026, 3, 1))
    ctx = SimpleNamespace(
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=date(2026, 4, 1)),
        cp=CompetencePeriod(year=2026, month=4),
        payment_date=date(2026, 4, 27),
        evt_id="event",
    )
    return handlers.ownership_change_effect(
        event,
        _working_days_terms(category),
        date(2026, 4, 16),
        TerminationCause.RESIGNATION,
        cast("_EventHandlerCtx", ctx),
    )


def test_the_notice_of_the_part_skips_the_weekend_and_the_holiday() -> None:
    """Easter Monday moves the tenth working day to 17 April.

    One day is unworked on the 16th; the part is of the ten days over 22,
    2,200 x 10 / 22 / 2 = 500.
    """
    effect = _effect(WorkerCategory.QUADRO)

    assert effect is not None
    (item,) = effect.items
    (decision,) = effect.decisions
    assert (item.quantity, item.amount, decision.amount) == (
        Decimal(1),
        Decimal("500.00"),
        Decimal("500.00"),
    )


def test_another_category_does_not_fall_under_the_clause() -> None:
    """The clause is of the quadri alone."""
    assert _effect(WorkerCategory.IMPIEGATO) is None
