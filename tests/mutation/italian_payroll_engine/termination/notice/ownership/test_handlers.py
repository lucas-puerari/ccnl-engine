"""The indemnity of who resigns after a change of ownership: what it records."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest
from pydantic import ValidationError

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.events import NoticeIndemnityEvent, TerminationTFREvent
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.ownership import handlers
from italian_payroll_engine.termination.notice.ownership.models import OwnershipChange
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_ACT = date(2026, 9, 10)
_CHANGED = date(2026, 6, 12)
_REASON = "ownership_change_indemnity_due"

run = partial(
    _run,
    9,
    ccnl="chimica-affini-pmi-unionchimica",
    level="H",
    category=WorkerCategory.QUADRO,
    hired=date(2024, 1, 1),
    ended=_ACT,
    ended_by=TerminationCause.RESIGNATION,
)
_EVENT = NoticeIndemnityEvent(_ACT, ownership_changed_on=_CHANGED)


def test_the_decision_and_the_entry() -> None:
    """The facts, the clause, the policy and the closing state."""
    month = run(_EVENT, TerminationTFREvent(_ACT, Decimal(0), Decimal("0.23")))
    (decision,) = [d for d in month.decisions if d.reason_code == _REASON]
    (item,) = [
        i for i in month.pay_items if i.kind == "ownership_change_indemnity_item"
    ]
    entries = {
        e.account: (e.amount, e.policy_decision_id)
        for e in month.ledger_entries
        if e.pay_item_id == item.item_id
    }

    assert (decision.capability, decision.status) == (
        "termination_notice",
        CalculationStatus.FINAL,
    )
    assert decision.rule.endswith(".ownership_change")
    assert decision.source is not None
    assert decision.source.page == "246"
    assert dict(decision.inputs) == {
        "received_on": "2026-09-10",
        "ended_on": "2026-09-10",
        "ownership_changed_on": "2026-06-12",
        "indemnity_months": Decimal(4),
        "monthly_pay": Decimal("3631.0625"),
        "divisor": Decimal(3),
    }
    policy = "it/earning/ownership_change_indemnity"
    assert entries == {
        AccountKind.CASH_EARNINGS: (Decimal("4841.42"), policy),
        AccountKind.SEPARATE_TAX: (Decimal("1113.53"), policy),
    }
    assert month.closing_state.termination.notice_paid_by is not None


def test_a_just_cause_has_the_whole_indemnity() -> None:
    """14,524.25 of notice in place of the third."""
    month = run(_EVENT, just_cause=True)
    reasons = {d.reason_code: d.amount for d in month.decisions}

    assert _REASON not in reasons
    assert reasons["notice_indemnity_due"] == Decimal("14524.25")


def test_the_change_does_not_follow_the_act() -> None:
    """The same day is a change before the act."""
    assert NoticeIndemnityEvent(_ACT, ownership_changed_on=_ACT)
    with pytest.raises(InvalidInputError, match="must not follow") as refused:
        NoticeIndemnityEvent(_ACT, ownership_changed_on=date(2026, 9, 11))
    assert refused.value.field == "NoticeIndemnityEvent.ownership_changed_on"
    with pytest.raises(InvalidInputError):
        NoticeIndemnityEvent(_ACT, ownership_changed_on="2026")  # type: ignore[arg-type]


def test_the_fact_the_band_misses_is_asked(monkeypatch: pytest.MonkeyPatch) -> None:
    """The issue is given back as it is, for a dismissal, and nothing is paid."""
    asked: list[TerminationCause] = []
    issue = CalculationIssue(
        "a_fact",
        "state the fact",
        CalculationStatus.PROVISIONAL,
        cause=IssueCause.CONDITION,
        blocks=False,
    )

    def unstated(_: object, cause: TerminationCause) -> EventEffect:
        asked.append(cause)
        return EventEffect(issues=[issue])

    monkeypatch.setattr(handlers, "_unstated", unstated)
    month = run(_EVENT)

    assert set(asked) == {TerminationCause.DISMISSAL}
    assert "a_fact" in {i.code for i in month.issues}
    assert _REASON not in {d.reason_code for d in month.decisions}


def test_a_level_without_a_band_follows_the_ordinary_rules(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """No notice of a dismissal to take the third of."""
    monkeypatch.setattr(handlers, "service_band", lambda *_: (None, None))
    month = run(_EVENT)

    assert _REASON not in {d.reason_code for d in month.decisions}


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
