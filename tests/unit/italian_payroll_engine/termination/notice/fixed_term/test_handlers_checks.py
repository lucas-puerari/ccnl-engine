"""The checks and the nil cases of a fixed-term contract ended early.

Turismo arts. 211 and 262: the employment ends on 15 August 2026, the term
is 30 September, 1.5 monthly pays of 2,333.333 are left.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.termination.notice.fixed_term.handlers import (
    handle_fixed_term_end,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.unit.italian_payroll_engine.termination.notice.builders import (
    handler_context,
    notice_of,
    notice_terms_of,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import EventEffect

_ENDED = date(2026, 8, 15)
_TERM = date(2026, 9, 30)
_D = TerminationCause.DISMISSAL
_R = TerminationCause.RESIGNATION


def _handled(**facts: object) -> EventEffect:
    term = facts.pop("term", _TERM)
    received = cast("date", facts.pop("received", _ENDED))
    paid_on = cast("date", facts.pop("paid_on", date(2026, 8, 27)))
    base: dict[str, object] = {
        "rules": notice_of("turismo-federalberghi"),
        "level": "4",
        "fixed_term": FixedTerm(term_ends_on=cast("date | None", term)),
        "permanent": False,
        "ended_on": _ENDED,
        "ended_by": _D,
        "just_cause": False,
    }
    terms = notice_terms_of(**(base | facts))
    return handle_fixed_term_end(
        NoticeIndemnityEvent(received), terms, handler_context(terms, paid_on)
    )


@pytest.mark.parametrize(
    ("facts", "paid_on", "received", "field", "words"),
    [
        (
            {"ended_on": None},
            date(2026, 8, 27),
            _ENDED,
            "Employment.employment_period",
            "needs Employment.employment_period.ended_on",
        ),
        (
            {},
            date(2026, 9, 27),
            _ENDED,
            "NoticeIndemnityEvent",
            "the last day of the employment, August 2026",
        ),
        (
            {},
            date(2026, 8, 27),
            date(2026, 8, 16),
            "NoticeIndemnityEvent.received_on",
            "must not follow the last day",
        ),
    ],
    ids=["no_end", "another_month", "act_after_the_end"],
)
def test_the_act_must_agree_with_the_employment(
    facts: dict[str, object],
    paid_on: date,
    received: date,
    field: str,
    words: str,
) -> None:
    """Each refusal names the field to correct."""
    with pytest.raises(InvalidInputError, match=words) as refused:
        _handled(paid_on=paid_on, received=received, **facts)

    assert refused.value.field == field


@pytest.mark.parametrize(
    ("facts", "code", "fact"),
    [
        ({"term": None}, "fixed_term_end_term_unknown", "term_ends_on"),
        ({"ended_by": None}, "fixed_term_end_cause_unknown", "ended_by"),
        ({"just_cause": None}, "fixed_term_end_just_cause_unknown", "just_cause"),
    ],
)
def test_a_fact_the_pay_left_depends_on_is_asked(
    facts: dict[str, object], code: str, fact: str
) -> None:
    """Nothing is decided and the indemnity is incomplete."""
    effect = _handled(**facts)

    assert effect.decisions == []
    assert effect.items == []
    assert [(i.code, i.fact, i.status, i.blocks) for i in effect.issues] == [
        (code, fact, CalculationStatus.INCOMPLETE, True)
    ]


def test_a_protected_parent_who_resigns_owes_nothing() -> None:
    """D.Lgs. 151/2001 art. 55: read as a just cause, no debt to the employer."""
    (decision,) = _handled(ended_by=_R, protected_parent=True).decisions

    assert (decision.reason_code, decision.amount) == (
        "fixed_term_end_not_owed",
        Decimal(0),
    )
    assert decision.inputs["just_cause"] == "true"


def test_an_end_within_the_probation_owes_nothing() -> None:
    """The act on the last day of the probation is in it."""
    effect = _handled(probation_until=_ENDED)

    assert [(d.reason_code, d.amount) for d in effect.decisions] == [
        ("fixed_term_end_in_probation", Decimal(0))
    ]
    assert effect.items == []


def test_a_contract_ended_at_its_term_has_no_pay_left() -> None:
    """The term is the last day: nil."""
    (decision,) = _handled(term=_ENDED).decisions

    assert (decision.reason_code, decision.amount) == (
        "fixed_term_ended_at_term",
        Decimal(0),
    )
