"""The end of a fixed-term contract before its term: checks, facts and nil cases."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    DismissalGround,
    FixedTerm,
)
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.termination.notice.fixed_term import handlers
from italian_payroll_engine.termination.notice.fixed_term.models import FixedTermEnd
from tests.unit.italian_payroll_engine.termination.notice.test_worker import _terms

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
_ENDED = date(2026, 8, 15)
_TERM = date(2026, 9, 30)


def _clause() -> FixedTermEnd:
    """Half of the pay left on a closure, and a worker who owes it too.

    Returns:
        A clause sourced like the Turismo one.
    """
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.notice is not None
    assert work.notice.fixed_term_end is not None
    source = work.notice.fixed_term_end.provenance
    return FixedTermEnd(
        closure_share=Decimal("0.5"), worker_owes=source, provenance=source
    )


def _handled(
    cause: TerminationCause,
    just_cause: bool | None,
    *,
    withheld: bool | None = None,
    **facts: object,
) -> EventEffect:
    """End on 15 August a term of 30 September: 1.5 months of 1,200 are left.

    Returns:
        The effect of the handler.
    """
    work = load_ccnl("turismo-federalberghi").work_rules
    assert work is not None
    assert work.notice is not None
    rules = work.notice.model_copy(update={"fixed_term_end": _clause()})
    terms = _terms(
        rules=rules,
        level="4",
        fixed_term=FixedTerm(term_ends_on=_TERM),
        ended_on=_ENDED,
        ended_by=cause,
        just_cause=just_cause,
        permanent=False,
        monthly=Decimal(1200),
        yearly_payments=Decimal(12),
        **facts,
    )
    ctx = SimpleNamespace(
        resolver=bundled_policies(),
        context=PolicyContext(year=2026, as_of=date(2026, 8, 1)),
        cp=CompetencePeriod(year=2026, month=8),
        payment_date=date(2026, 8, 27),
        evt_id="event",
    )
    event = NoticeIndemnityEvent(_ENDED, withheld_from_worker=withheld)
    return handlers.handle_fixed_term_end(event, terms, cast("_EventHandlerCtx", ctx))


def test_a_closure_owes_half_of_the_pay_left_to_a_covered_business() -> None:
    """1,200 x 1.5 x 0.5 = 900, sourced by the clause."""
    effect = _handled(
        TerminationCause.DISMISSAL,
        True,
        ground=DismissalGround.CLOSURE,
        closure_covered=True,
    )

    (decision,) = effect.decisions
    assert (decision.reason_code, decision.amount) == (
        "fixed_term_end_indemnity_due",
        Decimal("900.00"),
    )
    assert decision.source == _clause().provenance.location
    assert decision.status is CalculationStatus.FINAL
    assert decision.inputs == {
        "received_on": "2026-08-15",
        "ended_on": "2026-08-15",
        "term_ends_on": "2026-09-30",
        "cause": "dismissal",
        "just_cause": "true",
        "dismissal_ground": "closure",
        "months_left": Decimal("1.5"),
        "monthly_pay": Decimal(1200),
        "share": Decimal("0.5"),
    }


def test_a_worker_who_leaves_owes_the_whole_pay_left() -> None:
    """A resignation without just cause: 1,200 x 1.5 = 1,800."""
    effect = _handled(TerminationCause.RESIGNATION, False, withheld=True)

    (decision,) = effect.decisions
    assert decision.amount == Decimal("1800.00")


def test_a_resignation_without_a_stated_just_cause_names_the_fact() -> None:
    """Whether the worker owes depends on it."""
    effect = _handled(TerminationCause.RESIGNATION, None)

    assert [(i.code, i.fact) for i in effect.issues] == [
        ("fixed_term_end_just_cause_unknown", "just_cause")
    ]


@pytest.mark.parametrize(
    ("inps", "tfr"), [(True, False), (False, True)], ids=["inps", "tfr"]
)
def test_the_bases_follow_the_treatment_of_the_policy(
    inps: bool, tfr: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The whole 1,800 enters the bases the policy names, and no other."""
    treatment = SimpleNamespace(inps=inps, tfr=tfr)
    monkeypatch.setattr(handlers, "_treatment_from_resolution", lambda _: treatment)

    effect = _handled(TerminationCause.DISMISSAL, False)

    (intent,) = effect.intents
    amount = Decimal("1800.00")
    assert intent.policy_decision_id == "it/earning/fixed_term_indemnity"
    assert (effect.inps_delta, effect.apart_inps_delta, effect.tfr_delta) == (
        amount if inps else 0,
        amount if inps else 0,
        amount if tfr else 0,
    )
