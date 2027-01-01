"""Whole effects of the notice branches, including the clause's inputs."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.inputs import FixedTerm
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.termination.notice import handlers
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.handlers import (
    _handle_notice_indemnity,
    _not_owed,
    _owed_notice,
    _protected_resignation,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.rules import NoticePeriod
from italian_payroll_engine.termination.notice.services import NoticeTerms
from italian_payroll_engine.types import present

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.posting.services import Inputs


def _terms() -> NoticeTerms:
    """Use the ABI clause requiring the certified parent's month-end share.

    Returns:
        A 3000-euro monthly salary with the bundled ABI notice rule.
    """
    work = load_ccnl("bancari-abi").work_rules
    assert work is not None
    assert work.notice is not None
    return NoticeTerms(
        rules=work.notice,
        level="3A1L",
        seniority=None,
        ended_on=date(2026, 3, 31),
        ended_by=TerminationCause.RESIGNATION,
        just_cause=None,
        permanent=True,
        monthly=Decimal(3000),
        yearly_payments=Decimal(13),
        rule="notice:abi",
        rule_version="2026",
        protected_parent=True,
    )


def _decision(terms: NoticeTerms, reason: str, inputs: Inputs) -> CalculationDecision:
    """Return the complete zero-amount notice decision.

    Returns:
        The final decision with all its provenance and inputs.
    """
    return CalculationDecision(
        capability="termination_notice",
        status=CalculationStatus.FINAL,
        reason_code=reason,
        rule=terms.rule,
        rule_version=terms.rule_version,
        inputs=inputs,
        source=terms.source,
        amount=Decimal(0),
    )


@pytest.mark.parametrize(
    ("unworked", "reason"),
    [(0, "notice_worked"), (1, "notice_not_owed"), (None, "notice_not_owed")],
)
def test_not_owed_complete_decision(unworked: int | None, reason: str) -> None:
    """Zero unworked days are worked; one day and an unknown count are not owed."""
    terms = _terms()
    inputs: Inputs = {"cause": "death", "ended_on": "2026-03-31"}
    assert _not_owed(TerminationCause.DEATH, terms, inputs, unworked) == EventEffect(
        decisions=[_decision(terms, reason, inputs)]
    )


@pytest.mark.parametrize(
    ("day", "remaining", "amount"),
    [(10, "20", Decimal(2000)), (29, "1", Decimal(100))],
)
def test_certified_parent_paid_share(
    monkeypatch: pytest.MonkeyPatch, day: int, remaining: str, amount: Decimal
) -> None:
    """3000 / 30 = 100 daily; the 10th leaves 20 days, the 29th one."""
    terms = _terms()
    ctx = cast("_EventHandlerCtx", SimpleNamespace())
    expected = EventEffect(decisions=[_decision(terms, "notice_indemnity_due", {})])
    calls: list[tuple[object, ...]] = []

    def record(
        value: Decimal,
        actual_terms: NoticeTerms,
        inputs: Inputs,
        actual_ctx: _EventHandlerCtx,
        limitations: tuple[str, ...],
        *,
        tfr: bool,
    ) -> EventEffect:
        """Record the entire call and return its effect.

        Returns:
            The posted effect.
        """
        calls.append((value, actual_terms, dict(inputs), actual_ctx, limitations, tfr))
        return expected

    monkeypatch.setattr(handlers, "post", record)
    event = NoticeIndemnityEvent(
        date(2026, 3, day), protected_resignation_certified=True
    )
    assert (
        _protected_resignation(
            event,
            ctx,
            terms,
            TerminationCause.RESIGNATION,
            date(2026, 3, day),
            {"cause": "resignation", "protected_period": "true"},
        )
        == expected
    )
    assert calls == [
        (
            amount,
            terms,
            {
                "cause": "resignation",
                "protected_period": "true",
                "notice_last_day": "2026-03-31",
                "unworked_days": remaining,
                "monthly_pay": Decimal(3000),
            },
            ctx,
            (),
            True,
        )
    ]


def test_certified_parent_at_month_end_has_complete_zero_decision() -> None:
    """On March 31, 30 - min(31, 30) = 0: no indemnity or item."""
    terms = _terms()
    inputs: Inputs = {
        "cause": "resignation",
        "protected_period": "true",
        "notice_last_day": "2026-03-31",
        "unworked_days": "0",
        "monthly_pay": Decimal(3000),
    }
    event = NoticeIndemnityEvent(
        date(2026, 3, 31), protected_resignation_certified=True
    )
    assert _protected_resignation(
        event,
        cast("_EventHandlerCtx", SimpleNamespace()),
        terms,
        TerminationCause.RESIGNATION,
        date(2026, 3, 31),
        {"cause": "resignation", "protected_period": "true"},
    ) == EventEffect(decisions=[_decision(terms, "notice_worked", inputs)])


def _context(terms: NoticeTerms) -> _EventHandlerCtx:
    """Set up a March notice posting.

    Returns:
        The handler inputs for the selected notice terms.
    """
    payment = date(2026, 3, 31)
    return cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            notice=terms,
            cp=CompetencePeriod(year=2026, month=3),
            evt_id="notice",
            payment_date=payment,
            resolver=bundled_policies(),
            context=PolicyContext(2026, payment),
        ),
    )


def test_handler_pays_certified_parent_and_preserves_the_original_inputs() -> None:
    """An end on March 20 leaves ten days at €3,000/30, or €1,000."""
    end = date(2026, 3, 20)
    terms = replace(_terms(), ended_on=end)
    effect = _handle_notice_indemnity(
        NoticeIndemnityEvent(date(2026, 3, 18), protected_resignation_certified=True),
        _context(terms),
    )
    (decision,) = effect.decisions
    assert decision.amount == Decimal(1000)
    assert decision.inputs == {
        "cause": "resignation",
        "just_cause": "none",
        "received_on": "2026-03-18",
        "ended_on": "2026-03-20",
        "protected_period": "true",
        "notice_last_day": "2026-03-31",
        "unworked_days": "10",
        "monthly_pay": Decimal(3000),
    }


def test_handler_uses_certified_expiry_before_the_ordinary_notice() -> None:
    """Certified expiry gives a zero-amount exemption, not an ordinary band."""
    rules = present(present(load_ccnl("sanita-aran").work_rules).notice)
    cause = TerminationCause.FIXED_TERM_EXPIRY
    end = date(2026, 3, 31)
    terms = replace(
        _terms(),
        rules=rules,
        ended_by=cause,
        permanent=False,
        fixed_term=FixedTerm(term_ends_on=end),
    )
    (decision,) = _handle_notice_indemnity(
        NoticeIndemnityEvent(end), _context(terms)
    ).decisions
    assert (decision.reason_code, decision.amount, decision.source) == (
        "notice_not_owed_for_certified_ending",
        Decimal(0),
        rules.exempt_endings[cause].location,
    )


@pytest.mark.parametrize(("days", "short"), [(14, True), (15, False), (16, False)])
def test_fixed_term_resignation_without_band_uses_the_inclusive_contract_length(
    days: int, short: bool
) -> None:
    """A one-day notice threshold of 15 contracted days includes both endpoints."""
    rules = present(present(load_ccnl("sanita-aran").work_rules).notice)
    cause = TerminationCause.RESIGNATION
    terms = replace(
        _terms(),
        rules=rules,
        permanent=False,
        hired_on=date(2026, 3, 1),
        fixed_term=FixedTerm(term_ends_on=date(2026, 3, days)),
    )
    effect = _not_owed(cause, terms, {}, None)
    if short:
        (decision,) = effect.decisions
        assert (decision.reason_code, decision.amount) == (
            "notice_not_owed",
            Decimal(0),
        )
    else:
        (issue,) = effect.issues
        assert issue.code == "notice_band_missing"


def test_nonprotected_resignation_keeps_the_cause_and_end_for_dispatch(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Ordinary resignation is not a protected period, even at month end."""
    end = date(2026, 3, 31)
    cause = TerminationCause.RESIGNATION
    terms = replace(_terms(), rules=None, protected_parent=False, just_cause=False)
    ctx = _context(terms)
    event = NoticeIndemnityEvent(date(2026, 3, 21))
    nil = Mock(return_value=None)
    routed = Mock(return_value=(terms, None))
    owed = Mock(return_value=EventEffect())
    monkeypatch.setattr(handlers, "nil_reason", nil)
    monkeypatch.setattr(handlers, "resignation_terms", routed)
    monkeypatch.setattr(handlers, "_owed_notice", owed)
    _handle_notice_indemnity(event, ctx)
    assert nil.call_args.args == (event, terms, cause)
    assert routed.call_args.args == (event, terms, cause)
    owed.assert_called_once_with(
        event,
        ctx,
        terms,
        (cause, False),
        end,
        {
            "cause": "resignation",
            "just_cause": "false",
            "received_on": "2026-03-21",
            "ended_on": "2026-03-31",
        },
    )


def test_no_employer_notice_keeps_the_completed_period_for_the_zero_decision(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A just-cause dismissal has no employer notice; a completed band stays worked."""
    end = date(2026, 3, 31)
    cause = TerminationCause.DISMISSAL
    terms = replace(_terms(), ended_by=cause, protected_parent=False, just_cause=True)
    event = NoticeIndemnityEvent(date(2026, 3, 21))
    period = NoticePeriod(
        date(2026, 3, 22),
        end,
        NoticeBand(
            levels=(terms.level,), causes=(TerminationCause.RESIGNATION,), days=10
        ),
    )
    owed = Mock(return_value=None)
    monkeypatch.setattr(handlers, "owed_period", owed)
    monkeypatch.setattr(handlers, "resignation_period", Mock(return_value=period))
    (decision,) = _owed_notice(
        event, _context(terms), terms, (cause, True), end, {}
    ).decisions
    owed.assert_called_once_with(event, terms, (cause, True), end)
    assert (decision.reason_code, decision.amount) == ("notice_worked", Decimal(0))
