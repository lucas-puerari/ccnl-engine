"""Direct cases for opt-in termination notice exemptions."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import _EventHandlerCtx
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.termination.notice.end.exemption.handlers import (
    exempt_ending,
)
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.termination.notice.models import NoticeRules

_END = date(2026, 3, 31)
_EXPIRY = TerminationCause.FIXED_TERM_EXPIRY


@pytest.fixture
def rules() -> NoticeRules:
    """Use a contract with both ordinary notice and a sourced exemption.

    Returns:
        The rules without a fixed-term notice ratio, which exemptions do not need.
    """
    notice = present(present(load_ccnl("sanita-aran").work_rules).notice)
    return notice.model_copy(update={"fixed_term_contract_notice": None})


def _terms(
    rules: NoticeRules | None, cause: TerminationCause | None, *, term: bool = False
) -> NoticeTerms:
    return NoticeTerms(
        rules,
        "PROFESSIONISTI",
        None,
        _END,
        cause,
        None,
        not term,
        Decimal(1000),
        Decimal(13),
        "example:work_rules.notice",
        "1",
        fixed_term=FixedTerm(term_ends_on=_END) if term else None,
    )


@pytest.fixture
def context() -> _EventHandlerCtx:
    """Build the handler context for the exemption.

    Returns:
        A stub supplying the competence month, the only field the rule reads.
    """
    return Mock(spec=_EventHandlerCtx, cp=CompetencePeriod(year=2026, month=3))


@pytest.mark.parametrize("cause", [None, TerminationCause.DISMISSAL])
def test_ordinary_endings_fall_through(
    cause: TerminationCause | None, rules: NoticeRules, context: _EventHandlerCtx
) -> None:
    """Only the certified contractual causes use the exemption lookup."""
    result = exempt_ending(NoticeIndemnityEvent(_END), _terms(rules, cause), context)
    assert result is None


@pytest.mark.parametrize("with_notice", [False, True])
def test_unconfigured_exemption_blocks(
    with_notice: bool, rules: NoticeRules, context: _EventHandlerCtx
) -> None:
    """A certified cause without a signed exemption cannot settle as zero."""
    configured = (
        rules.model_copy(update={"exempt_endings": {}}) if with_notice else None
    )
    result = present(
        exempt_ending(
            NoticeIndemnityEvent(_END), _terms(configured, _EXPIRY, term=True), context
        )
    )
    (issue,) = result.issues
    assert issue.blocks
    assert issue.code == "notice_exemption_missing"
    assert not result.decisions


def test_expiry_needs_a_fixed_term(
    rules: NoticeRules, context: _EventHandlerCtx
) -> None:
    """A permanent contract cannot activate the fixed-term expiry exemption."""
    with pytest.raises(InvalidInputError, match="requires a fixed-term"):
        exempt_ending(NoticeIndemnityEvent(_END), _terms(rules, _EXPIRY), context)


@pytest.mark.parametrize("cause", [_EXPIRY, TerminationCause.RECRUITMENT_REVOKED])
def test_exemption_selects_its_own_rule(
    cause: TerminationCause, rules: NoticeRules, context: _EventHandlerCtx
) -> None:
    """The selected clause supplies the source and neither party owes notice."""
    result = present(
        exempt_ending(
            NoticeIndemnityEvent(_END),
            _terms(rules, cause, term=cause is _EXPIRY),
            context,
        )
    )
    (decision,) = result.decisions
    assert decision.amount == 0
    assert decision.source == rules.exempt_endings[cause].location
    assert decision.rule.endswith(f".exempt_endings.{cause.value}")
    assert not result.items
