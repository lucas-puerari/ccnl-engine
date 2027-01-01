"""Ordinary ABI fund support pays an advance without losing TFR pay."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.support.handlers import handle_wage_support
from italian_payroll_engine.absence.payer.models import DayCover
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import WageSupportEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx

D = Decimal
_CLAIM = WageSupportEvent(date(2026, 3, 10), D(20), D(160), D(3200), D(20), D(400))


def _context(event: WageSupportEvent) -> _EventHandlerCtx:
    """Use a run employed from 10 to 12 March inclusive.

    Returns:
        The ABI context with its published 2026 ceiling.
    """
    req = _req(
        3, event, slug="bancari-abi", level="1e2A", category=WorkerCategory.IMPIEGATO
    )
    return event_context(
        replace(
            req,
            employment_period=EmploymentPeriod(date(2026, 3, 10), date(2026, 3, 12)),
        )
    )


@pytest.mark.parametrize("day", [10, 11, 12])
def test_advance_deducts_ordinary_pay_but_preserves_tfr(day: int) -> None:
    """ABI art. 10(2): 60% of 20 x 20, capped at 20/160 of EUR 1622.62."""
    event = replace(_CLAIM, event_date=date(2026, 3, day))
    effect = handle_wage_support(event, _context(event))
    # The general floor (1423.69 x 20/160 x .9416) is lower.
    allowance = (D("1622.62") / 8).quantize(D(".01"))
    assert {i.kind: i.amount for i in effect.items} == {
        "absence_deduction": D(400),
        "maternity_item": allowance,
    }
    assert [i.item_id for i in effect.items] == ["evt0_deduction", "evt0_inps"]
    assert (effect.tfr_delta, effect.inps_delta, effect.irpef_delta, effect.cover) == (
        D(0),
        D(-400),
        allowance - 400,
        DayCover.INSURER,
    )
    (decision,) = effect.decisions
    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        "ccnl_treatment_applied",
        allowance,
    )
    assert decision.rule.endswith(".wage_support")
    assert decision.rule_version
    assert decision.source is not None
    assert decision.inputs == {"hours": D(20), "monthly_maximum": D("1622.62")}
    assert not effect.issues


@pytest.mark.parametrize("day", [9, 13])
def test_wage_support_must_fall_within_employment(day: int) -> None:
    """Both a date before hire and a date after separation are refused."""
    event = replace(_CLAIM, event_date=date(2026, 3, day))
    with pytest.raises(InvalidInputError) as error:
        handle_wage_support(event, _context(event))
    assert (error.value.field, error.value.feature) == (
        "WageSupportEvent.event_date",
        "wage_support",
    )
    assert str(error.value).removeprefix("WageSupportEvent.event_date ") == (
        "must be in the employed days of the monthly pay run"
    )


@pytest.mark.parametrize("missing", ["rules", "clause", "limits"])
def test_no_advance_without_a_rule_and_a_current_ceiling(missing: str) -> None:
    """A missing or not-yet-effective ceiling prevents posting and blocks the result."""
    if missing == "rules":
        ctx = _context(_CLAIM)
        ctx = replace(ctx, insured=replace(present(ctx.insured), rules=None))
    elif missing == "clause":
        ctx = event_context(_req(3, _CLAIM))
    else:
        ctx = _context(_CLAIM)
        terms = present(ctx.insured)
        rules = present(terms.rules)
        support = present(rules.wage_support)
        # A table published for a later period cannot be read in March.
        later = support.limits[0].model_copy(update={"valid_from": date(2026, 4, 1)})
        support = support.model_copy(update={"limits": (later,)})
        ctx = replace(
            ctx,
            insured=replace(
                terms, rules=rules.model_copy(update={"wage_support": support})
            ),
        )
    effect = handle_wage_support(_CLAIM, ctx)
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.status, issue.cause, issue.blocks) == (
        "wage_support_limits_missing",
        CalculationStatus.INCOMPLETE,
        IssueCause.RULE,
        True,
    )
    assert issue.message == "no wage-support rule or published ceiling on 2026-03-10"
    assert issue.capability == "wage_support"


def test_hourly_run_deducts_hours_included_in_ordinary_pay() -> None:
    """When the 20 hours are in ordinary pay, deduct 400 and advance 1622.62/8."""
    ctx = _context(_CLAIM)
    ctx = replace(ctx, insured=replace(present(ctx.insured), paid_by_the_hour=True))
    effect = handle_wage_support(_CLAIM, ctx)
    assert [(i.kind, i.amount) for i in effect.items] == [
        ("absence_deduction", D(400)),
        ("maternity_item", D("202.83")),
    ]
    assert effect.tfr_delta == 0


@pytest.mark.parametrize("has_terms", [True, False])
def test_wage_support_without_an_employed_span_is_outside_the_run(
    *, has_terms: bool
) -> None:
    """Without a span, no date can qualify for payment in this run."""
    ctx = _context(_CLAIM)
    terms = replace(present(ctx.insured), employed=None) if has_terms else None
    with pytest.raises(InvalidInputError) as error:
        handle_wage_support(_CLAIM, replace(ctx, insured=terms))
    assert (error.value.feature, error.value.field) == (
        "wage_support",
        "WageSupportEvent.event_date",
    )
