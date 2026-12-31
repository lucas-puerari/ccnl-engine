"""Direct checks of wage support limits, claim validation and posting."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import Any
from unittest.mock import patch

import pytest

from italian_payroll_engine.absence.insured.loaders import load_insured_absence_rates
from italian_payroll_engine.absence.insured.support.handlers import handle_wage_support
from italian_payroll_engine.absence.insured.support.inputs import wage_support_errors
from italian_payroll_engine.absence.insured.support.rules import support_pay
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect, _EventHandlerCtx
from italian_payroll_engine.event.registry.handlers import _HANDLER_REGISTRY
from italian_payroll_engine.events import WageSupportEvent
from italian_payroll_engine.types import present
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


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("event_date", "2026-03-10"),
        ("scheduled_hours", Decimal(0)),
        ("reference_monthly_pay", Decimal(0)),
        ("hours", Decimal(161)),
        ("deduction", Decimal("-0.01")),
    ],
)
def test_claim_rejection_names_the_correct_field(field: str, value: object) -> None:
    """Covered hours cannot exceed scheduled hours; deductions cannot be negative."""
    changes: dict[str, Any] = {field: value}
    with pytest.raises(InvalidInputError) as rejected:
        replace(_CLAIM, **changes)
    assert (rejected.value.field, rejected.value.feature) == (
        f"WageSupportEvent.{field}",
        "wage_support",
    )


def test_a_claim_can_cover_all_scheduled_hours_without_a_deduction() -> None:
    """A claim may cover 160 of 160 hours already left out of ordinary pay."""
    claim = replace(_CLAIM, hours=Decimal(160), deduction=Decimal(0))
    assert (claim.hours, claim.deduction) == (Decimal(160), Decimal(0))


@pytest.mark.parametrize(("rate", "advance"), [("0.6", "576"), ("0.9", "720")])
def test_uncapped_support_selects_the_higher_net_comparator(
    rate: str, advance: str
) -> None:
    """EUR 800 lost: the comparator pays 80% less 10%, the fund has no reduction."""
    work = present(load_ccnl("bancari-abi").work_rules)
    terms = present(present(work.insured_absence).wage_support)
    claim = replace(_CLAIM, reference_hourly_pay=Decimal(10))
    limits = present(terms.limits_at(claim.event_date))
    general = load_insured_absence_rates().wage_guarantee.model_copy(
        update={
            "rate": Decimal("0.8"),
            "worker_share": Decimal("0.1"),
        }
    )
    assert support_pay(claim, Decimal(rate), limits, general) == Decimal(advance)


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
    assert terms.employed is not None
    hourly = replace(
        terms, paid_by_the_hour=True, employed=(terms.employed[0], _CLAIM.event_date)
    )
    posted = handle_wage_support(_CLAIM, replace(ctx, insured=hourly))
    assert posted.cover is DayCover.INSURER
    assert posted.tfr_delta == 0
    assert posted.inps_delta == Decimal(-1600)
    assert posted.irpef_delta == Decimal("-788.69")
    assert [
        (item.item_id.rsplit("_", 1)[-1], item.amount) for item in posted.items
    ] == [
        ("deduction", Decimal(1600)),
        ("inps", Decimal("811.31")),
    ]
    (decision,) = posted.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.source == limits.provenance.location
    assert decision.inputs == {
        "hours": Decimal(80),
        "monthly_maximum": Decimal("1622.62"),
    }
    assert decision.amount == Decimal("811.31")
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
        (issue,) = result.issues
        assert (issue.code, issue.status, issue.cause, issue.capability) == (
            "wage_support_limits_missing",
            CalculationStatus.INCOMPLETE,
            IssueCause.RULE,
            "wage_support",
        )
    for out_of_span in (
        None,
        replace(terms, employed=None),
        replace(terms, employed=(date(2026, 4, 1), date(2026, 4, 30))),
    ):
        with pytest.raises(InvalidInputError) as rejected:
            handle_wage_support(_CLAIM, replace(ctx, insured=out_of_span))
        assert (rejected.value.field, rejected.value.feature) == (
            "WageSupportEvent.event_date",
            "wage_support",
        )
