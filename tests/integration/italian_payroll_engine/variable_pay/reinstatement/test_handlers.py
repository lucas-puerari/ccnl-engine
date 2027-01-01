"""Sign, period boundaries and missing-fact regression cases for past pay."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.repository.ports import BundledKnowledgeRepository
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run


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


def _assert_notice(result: PeriodResult, code: str, text: str) -> None:
    """Check every part of the provenance-bearing provisional issue."""
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    rule = contract.reinstatement_backpay
    assert rule is not None
    assert rule.location is not None
    (issue,) = (i for i in result.issues if i.code == code)
    assert (
        issue.message
        == f"{rule.location.section}: "
        + {
            "reinstatement_table_unknown": (
                f"no salary table for {text}; this month is not priced"
            ),
            "reinstatement_paid_unknown": (
                "state already_paid for the span before backpay can be settled"
            ),
            "reinstatement_overpaid": "already_paid exceeds priced pay",
        }[code]
    )
    assert issue.source == rule.location
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False


def test_day_share_and_full_offset() -> None:
    """Sixteen of 31 January days: 2132.25 * 16 / 31 = 1100.52."""
    start, end = date(2026, 1, 16), date(2026, 1, 31)
    assert _amount(_run(start, end, Decimal(0))) == Decimal("1100.52")
    assert _amount(_run(start, end, Decimal("1100.52"))) == Decimal(0)


def test_unknown_payment_and_table_do_not_invent_pay() -> None:
    """Before the first table nothing can be priced; unknown offsets pay nothing."""
    start, end = date(2023, 12, 1), date(2023, 12, 31)
    missing = _run(start, end, Decimal(0))
    assert _amount(missing) == Decimal(0)
    paid = _run(date(2026, 1, 1), date(2026, 1, 31), None)
    assert _amount(paid) == Decimal(0)
    _assert_notice(missing, "reinstatement_table_unknown", "2023-12")
    _assert_notice(paid, "reinstatement_paid_unknown", "already_paid")


def test_offset_never_reverses_sign() -> None:
    """An offset beyond the fixed pay must not create negative arrears."""
    result = _run(date(2026, 1, 1), date(2026, 1, 31), Decimal(3000))
    assert _amount(result) == Decimal(0)
    _assert_notice(result, "reinstatement_overpaid", "exceeds priced pay")


def test_no_rule_on_other_agreement() -> None:
    """A rule absent from the agreement must never create an arrears posting."""
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(0)
        )
    )
    assert _amount(result) == Decimal(0)


def test_declared_deductions_are_attached_to_the_prior_month() -> None:
    """EUR 600 deductions reduce two separately taxed EUR 2,088.84 months once."""
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2025, 1, 1),
            date(2025, 2, 28),
            Decimal(0),
            Decimal("0.23"),
            Decimal(600),
        ),
        ccnl_id="universita-aran",
        level_code="COLLABORATORE",
    )
    taxes = [
        decision.amount
        for decision in result.decisions
        if decision.reason_code == "separate_taxation"
        and decision.capability == "contract_renewal_arrears"
    ]
    assert taxes == [Decimal(0), Decimal("270.48")]


def test_invalid_dates_and_future_month() -> None:
    """A span cannot end after the payment month; dates must be dates."""
    for index in range(3):
        args: list[object] = [date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31)]
        args[index] = "2026-01-01"
        with pytest.raises(InvalidInputError):
            ReinstatementBackpayEvent(*args)  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="payment month"):
        _run(date(2026, 3, 1), date(2026, 4, 1), Decimal(0))
