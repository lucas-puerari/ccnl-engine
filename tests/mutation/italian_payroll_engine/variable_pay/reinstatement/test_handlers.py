"""Sign, period boundaries and missing-fact regression cases for past pay."""

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.repository import BundledKnowledgeRepository
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    ReinstatementTerms,
    _handle_reinstatement,
    _priced_parts,
)
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def _run(first: date, last: date, paid: Decimal | None) -> PeriodResult:
    """Settle a past span in the March 2026 run.

    Returns:
        The payroll result for the run.
    """
    return commercio_run(
        ReinstatementBackpayEvent(date(2026, 3, 10), first, last, already_paid=paid),
        ccnl_id="universita-aran",
        level_code="COLLABORATORE",
    )


def _amount(result: PeriodResult) -> Decimal:
    """Sum the arrears posted for this event only.

    Returns:
        The amount posted to the arrears item.
    """
    return sum(
        (p.amount for p in result.pay_items if p.kind == "contract_renewal_arrears"),
        Decimal(0),
    )


def test_day_share_and_full_offset() -> None:
    """Sixteen of 31 January days: 2132.25 * 16 / 31 = 1100.52."""
    start, end = date(2026, 1, 16), date(2026, 1, 31)
    assert _amount(_run(start, end, Decimal(0))) == Decimal("1100.52")
    assert _amount(_run(start, end, Decimal("1100.52"))) == Decimal(0)


def test_unknown_payment_and_table_do_not_invent_pay() -> None:
    """Before the first table nothing can be priced; unknown offsets pay nothing."""
    start, end = date(2023, 12, 1), date(2023, 12, 31)
    assert _amount(_run(start, end, Decimal(0))) == Decimal(0)
    assert _amount(_run(date(2026, 1, 1), date(2026, 1, 31), None)) == Decimal(0)


def test_offset_never_reverses_sign() -> None:
    """An offset beyond the fixed pay must not create negative arrears."""
    assert _amount(_run(date(2026, 1, 1), date(2026, 1, 31), Decimal(3000))) == Decimal(
        0
    )


def test_invalid_paid() -> None:
    """Amounts must be nonnegative; no negative deductions."""
    with pytest.raises(InvalidInputError):
        ReinstatementBackpayEvent(
            date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(-1)
        )


def test_no_rule_on_other_agreement() -> None:
    """A rule absent from the agreement must never create an arrears posting."""
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(0)
        )
    )
    assert _amount(result) == Decimal(0)


def test_missing_rule_or_source() -> None:
    """Without a sourced rule the handler must not pay another agreement."""
    event = ReinstatementBackpayEvent(
        date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(0)
    )
    ctx = cast("_EventHandlerCtx", Mock(backpay=None))
    assert (
        _handle_reinstatement(event, ctx).issues[0].code == "reinstatement_rule_unknown"
    )
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    assert contract.reinstatement_backpay is not None
    missing = contract.reinstatement_backpay.model_copy(update={"location": None})
    unsourced = contract.model_copy(update={"reinstatement_backpay": missing})
    ctx = cast(
        "_EventHandlerCtx",
        Mock(
            backpay=ReinstatementTerms(
                unsourced, contract.level_by_code("COLLABORATORE")
            )
        ),
    )
    assert (
        _handle_reinstatement(event, ctx).issues[0].code == "reinstatement_rule_unknown"
    )


def test_missing_historical_allowance_and_seniority() -> None:
    """Missing source tables and priced seniority must not be made up."""
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    level = contract.level_by_code("COLLABORATORE")
    allowance = level.fixed_allowances[0]
    late = TimeSeries(periods=allowance.monthly.periods[1:])
    level = level.model_copy(
        update={"fixed_allowances": (allowance.model_copy(update={"monthly": late}),)}
    )
    ctx = cast("_EventHandlerCtx", Mock(backpay=ReinstatementTerms(contract, level)))
    event = ReinstatementBackpayEvent(
        date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(0)
    )
    parts, issues = _priced_parts(event, ctx, ReinstatementTerms(contract, level))
    assert parts == [(date(2026, 1, 1), Decimal("1949.99"))]
    assert issues[0].code == "reinstatement_table_unknown"
    presence_only = allowance.model_copy(update={"reinstatement_relevant": False})
    excluded = level.model_copy(update={"fixed_allowances": (presence_only,)})
    excluded_parts, excluded_issues = _priced_parts(
        event, ctx, ReinstatementTerms(contract, excluded)
    )
    assert excluded_parts == [(date(2026, 1, 1), Decimal("1949.99"))]
    assert not excluded_issues
    increments = contract.parameters.seniority_increments.model_copy(
        update={"maximum_count": 1}
    )
    parameters = contract.parameters.model_copy(
        update={"seniority_increments": increments}
    )
    aged = contract.model_copy(update={"parameters": parameters})
    ctx = cast("_EventHandlerCtx", Mock(backpay=ReinstatementTerms(aged, level)))
    effect = _handle_reinstatement(event, ctx)
    assert effect.issues[0].code == "reinstatement_seniority_unknown"


def test_reversed_span() -> None:
    """First and last dates must be ordered."""
    with pytest.raises(InvalidInputError):
        ReinstatementBackpayEvent(date(2026, 3, 1), date(2026, 2, 1), date(2026, 1, 31))
