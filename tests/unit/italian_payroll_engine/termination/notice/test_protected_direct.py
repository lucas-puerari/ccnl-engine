"""Direct settlement of the protected parent's certified resignation."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.termination.notice import handlers
from italian_payroll_engine.termination.notice.handlers import _protected_resignation
from italian_payroll_engine.termination.notice.inputs import NoticeIndemnityEvent

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.event.handlers import _EventHandlerCtx
    from italian_payroll_engine.termination.notice.posting.services import Inputs
    from italian_payroll_engine.termination.notice.services import NoticeTerms


def _terms(
    *, protected: bool = True, rules: bool = True, month_end: bool = True
) -> NoticeTerms:
    """Provide only the terms read by the protected-resignation clause.

    Returns:
        A typed stub with a monthly salary of 3000.
    """
    return cast(
        "NoticeTerms",
        SimpleNamespace(
            protected_parent=protected,
            rules=SimpleNamespace(protected_resignation_month_end=month_end)
            if rules
            else None,
            monthly=Decimal(3000),
        ),
    )


@pytest.mark.parametrize(
    ("cause", "protected", "rules", "month_end", "certified"),
    [
        (TerminationCause.DISMISSAL, True, True, True, True),
        (TerminationCause.RESIGNATION, False, True, True, True),
        (TerminationCause.RESIGNATION, True, False, True, True),
        (TerminationCause.RESIGNATION, True, True, False, True),
        (TerminationCause.RESIGNATION, True, True, True, False),
    ],
)
def test_only_certified_eligible_resignations(
    cause: TerminationCause,
    protected: bool,
    rules: bool,
    month_end: bool,
    certified: bool,
) -> None:
    """Every prerequisite independently prevents a protected settlement."""
    event = NoticeIndemnityEvent(
        date(2026, 3, 10), protected_resignation_certified=certified
    )
    ctx = cast("_EventHandlerCtx", SimpleNamespace())
    assert (
        _protected_resignation(
            event,
            ctx,
            _terms(protected=protected, rules=rules, month_end=month_end),
            cause,
            date(2026, 3, 10),
            {},
        )
        is None
    )


def test_protected_month_end_and_positive_share(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A 29th-day exit pays one thirtieth, while the 30th is already worked."""
    captured: list[tuple[Decimal, dict[str, object], bool]] = []
    effect = EventEffect()

    def fake_post(
        amount: Decimal,
        terms: NoticeTerms,
        inputs: Inputs,
        ctx: _EventHandlerCtx,
        issues: tuple[object, ...],
        *,
        tfr: bool,
    ) -> EventEffect:
        """Capture the amount posted on the qualifying date.

        Returns:
            The stub effect.
        """
        captured.append((amount, dict(inputs), tfr))
        return effect

    monkeypatch.setattr(handlers, "post", fake_post)
    terms = _terms()
    ctx = cast("_EventHandlerCtx", SimpleNamespace())
    event = NoticeIndemnityEvent(
        date(2026, 3, 10), protected_resignation_certified=True
    )
    assert (
        _protected_resignation(
            event, ctx, terms, TerminationCause.RESIGNATION, date(2026, 3, 29), {}
        )
        is effect
    )
    assert captured == [
        (
            Decimal(100),
            {
                "notice_last_day": "2026-03-31",
                "unworked_days": "1",
                "monthly_pay": Decimal(3000),
            },
            True,
        )
    ]

    decision = cast("CalculationDecision", object())
    seen: list[tuple[str, Decimal, dict[str, object]]] = []

    def fake_decided(
        terms: NoticeTerms, reason: str, amount: Decimal, inputs: Inputs
    ) -> CalculationDecision:
        """Record the nil decision at the inclusive 30th-day boundary.

        Returns:
            The stub decision.
        """
        seen.append((reason, amount, dict(inputs)))
        return decision

    monkeypatch.setattr(handlers, "decided", fake_decided)
    settled = _protected_resignation(
        event, ctx, terms, TerminationCause.RESIGNATION, date(2026, 3, 30), {}
    )
    assert settled is not None
    assert settled.decisions == [decision]
    assert seen == [
        (
            "notice_worked",
            Decimal(0),
            {
                "notice_last_day": "2026-03-31",
                "unworked_days": "0",
                "monthly_pay": Decimal(3000),
            },
        )
    ]


@pytest.mark.parametrize("ended", [date(2026, 2, 28), date(2028, 2, 29)])
def test_a_resignation_at_the_end_of_february_is_owed_nothing(ended: date) -> None:
    """Art. 88(3) pays to the end of the month, which is already over."""
    event = NoticeIndemnityEvent(ended, protected_resignation_certified=True)
    ctx = cast("_EventHandlerCtx", SimpleNamespace())
    inputs: dict[str, object] = {}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(handlers, "decided", lambda *values: values[1:3])
        settled = _protected_resignation(
            event,
            ctx,
            _terms(),
            TerminationCause.RESIGNATION,
            ended,
            cast("Inputs", inputs),
        )
    assert settled is not None
    (decision,) = settled.decisions
    assert cast("tuple[str, Decimal]", decision) == ("notice_worked", Decimal(0))
