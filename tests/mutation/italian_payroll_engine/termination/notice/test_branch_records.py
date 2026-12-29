"""Whole effects of the notice branches, including the clause's inputs."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice import handlers
from italian_payroll_engine.termination.notice.handlers import (
    _not_owed,
    _protected_resignation,
)
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent
from italian_payroll_engine.termination.notice.services import NoticeTerms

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
