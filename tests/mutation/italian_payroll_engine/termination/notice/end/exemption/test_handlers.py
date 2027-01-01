"""What a certified ending records, and the input it refuses."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.termination.notice.end.exemption.handlers import (
    exempt_ending,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from tests.mutation.italian_payroll_engine.termination.notice.test_worker import (
    _terms,
)

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.services import NoticeTerms

_END = date(2026, 3, 31)


def _expiry(fixed_term: FixedTerm | None) -> NoticeTerms:
    work = load_ccnl("sanita-aran").work_rules
    assert work is not None
    assert work.notice is not None
    return _terms(
        rules=work.notice,
        ended_on=_END,
        ended_by=TerminationCause.FIXED_TERM_EXPIRY,
        fixed_term=fixed_term,
        permanent=fixed_term is None,
    )


def _context() -> _EventHandlerCtx:
    return Mock(spec=_EventHandlerCtx, cp=CompetencePeriod(year=2026, month=3))


def test_the_decision_records_the_cause_and_the_last_day() -> None:
    """A term reached on 31 March 2026."""
    terms = _expiry(FixedTerm(term_ends_on=_END))

    effect = exempt_ending(NoticeIndemnityEvent(_END), terms, _context())

    assert effect is not None
    (decision,) = effect.decisions
    assert dict(decision.inputs) == {
        "cause": "fixed_term_expiry",
        "ended_on": "2026-03-31",
    }


def test_an_expiry_without_a_fixed_term_names_the_contract() -> None:
    """The refusal points at the contract type."""
    with pytest.raises(InvalidInputError) as refused:
        exempt_ending(NoticeIndemnityEvent(_END), _expiry(None), _context())

    assert (refused.value.field, refused.value.feature) == (
        "Employment.contract_type",
        "termination_notice",
    )
