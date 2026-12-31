"""Direct checks of wage support limits, claim validation and posting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.support.handlers import handle_wage_support
from italian_payroll_engine.absence.insured.support.inputs import wage_support_errors
from italian_payroll_engine.absence.insured.support.rules import support_pay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.event.registry.handlers import _HANDLER_REGISTRY
from italian_payroll_engine.events import WageSupportEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_CLAIM = WageSupportEvent(
    date(2026, 3, 10),
    Decimal(80),
    Decimal(160),
    Decimal(3300),
    Decimal(20),
    Decimal(1600),
)


def test_monthly_claims_cannot_reuse_the_ceiling() -> None:
    """One claim is valid; two must be aggregated before calculation."""
    assert wage_support_errors([object(), _CLAIM]) == ()
    assert wage_support_errors([_CLAIM, _CLAIM])
    with pytest.raises(InvalidInputError, match="hours"):
        replace(_CLAIM, hours=Decimal(161))


def test_handler_prices_the_claim_and_rejects_missing_terms() -> None:
    """Half of 1622.62 beats the reduced general ceiling and caps 960."""
    seen: list[_EventHandlerCtx] = []

    def capture(_event: WageSupportEvent, ctx: _EventHandlerCtx) -> EventEffect:
        seen.append(ctx)
        return EventEffect()

    with patch.dict(_HANDLER_REGISTRY, {WageSupportEvent: capture}):
        commercio_run(_CLAIM, ccnl_id="bancari-abi", level_code="1e2A")
    (ctx,) = seen
    terms = ctx.insured
    assert terms is not None
    assert terms.rules is not None
    rules = terms.rules.wage_support
    assert rules is not None
    limits = rules.limits_at(_CLAIM.event_date)
    assert limits is not None
    assert rules.limits_at(date(2025, 12, 31)) is None
    assert rules.limits_at(date(2027, 1, 1)) is None
    assert support_pay(
        _CLAIM, rules.rate, limits, terms.rates.wage_guarantee
    ) == Decimal("811.31")
    posted = handle_wage_support(_CLAIM, ctx)
    assert posted.cover is DayCover.INSURER
    assert posted.tfr_delta == 0
    assert posted.inps_delta == Decimal(-1600)
    assert posted.irpef_delta == Decimal("-788.69")
    for unavailable in (
        replace(terms, rules=None),
        replace(terms, rules=terms.rules.model_copy(update={"wage_support": None})),
        replace(terms, employed=(date(2027, 1, 1), date(2027, 1, 31))),
    ):
        claim = (
            _CLAIM
            if unavailable.rules is None or unavailable.rules.wage_support is None
            else replace(_CLAIM, event_date=date(2027, 1, 1))
        )
        result = handle_wage_support(claim, replace(ctx, insured=unavailable))
        assert not result.items
        assert [issue.code for issue in result.issues] == [
            "wage_support_limits_missing"
        ]
    for out_of_span in (
        None,
        replace(terms, employed=None),
        replace(terms, employed=(date(2026, 4, 1), date(2026, 4, 30))),
    ):
        with pytest.raises(InvalidInputError, match="monthly pay run"):
            handle_wage_support(_CLAIM, replace(ctx, insured=out_of_span))
