"""Sign, period boundaries and missing-fact regression cases for past pay."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.request.events.validators import (
    reinstatement_overlap_errors,
)
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.repository.ports import BundledKnowledgeRepository
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    ReinstatementTerms,
    _add_arrears,
    _handle_reinstatement,
    _months,
    _notice,
    _priced_parts,
)
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run
from tests.unit.italian_payroll_engine.event.builders import event_context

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
    ctx = cast("_EventHandlerCtx", Mock(backpay=None, payment_date=date(2026, 3, 27)))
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
            ),
            payment_date=date(2026, 3, 27),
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
    assert contract.reinstatement_backpay is not None
    rule = contract.reinstatement_backpay
    assert rule.location is not None
    assert issues[0].message == (
        f"{rule.location.section}: no fixed allowance table for 2026-01"
    )
    assert issues[0].status is CalculationStatus.PROVISIONAL
    assert issues[0].cause is IssueCause.CONDITION
    assert issues[0].source == rule.location
    assert issues[0].blocks is False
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
    ctx = cast(
        "_EventHandlerCtx",
        Mock(backpay=ReinstatementTerms(aged, level), payment_date=date(2026, 3, 27)),
    )
    effect = _handle_reinstatement(event, ctx)
    assert effect.issues[0].code == "reinstatement_seniority_unknown"
    assert effect.issues[0].message == (
        f"{rule.location.section}: historical seniority increments cannot be "
        "priced from the fixed minimum alone"
    )
    assert effect.issues[0].status is CalculationStatus.PROVISIONAL
    assert effect.issues[0].source == rule.location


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


def test_month_boundaries_and_year_change() -> None:
    """Both endpoints count, including leap day and the December rollover."""
    assert _months(date(2024, 2, 29), date(2024, 3, 1)) == [
        (date(2024, 2, 1), 1),
        (date(2024, 3, 1), 1),
    ]
    assert _months(date(2025, 12, 31), date(2026, 1, 1)) == [
        (date(2025, 12, 1), 1),
        (date(2026, 1, 1), 1),
    ]


def test_invalid_dates_and_future_month() -> None:
    """A span cannot end after the payment month; dates must be dates."""
    for index in range(3):
        args: list[object] = [date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31)]
        args[index] = "2026-01-01"
        with pytest.raises(InvalidInputError):
            ReinstatementBackpayEvent(*args)  # type: ignore[arg-type]
    with pytest.raises(InvalidInputError, match="payment month"):
        _run(date(2026, 3, 1), date(2026, 4, 1), Decimal(0))


def test_overlapping_months_and_nested_spans() -> None:
    """Two statements cannot price the same day, including an inner span."""

    def event(first: date, last: date) -> ReinstatementBackpayEvent:
        return ReinstatementBackpayEvent(date(2026, 3, 10), first, last, Decimal(0))

    outer = event(date(2025, 1, 1), date(2025, 3, 31))
    inner = event(date(2025, 2, 1), date(2025, 2, 28))
    later = event(date(2025, 3, 31), date(2025, 4, 1))
    assert len(reinstatement_overlap_errors((outer, inner, later))) == 2
    assert (
        reinstatement_overlap_errors((
            outer,
            event(date(2025, 4, 1), date(2025, 4, 30)),
        ))
        == ()
    )


def test_notice_source_and_status() -> None:
    """The notice retains the contract section and source, not a generic citation."""
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    rule = contract.reinstatement_backpay
    assert rule is not None
    assert rule.location is not None
    ctx = cast(
        "_EventHandlerCtx",
        Mock(
            backpay=ReinstatementTerms(
                contract, contract.level_by_code("COLLABORATORE")
            )
        ),
    )
    issue = _notice(ctx, "reinstatement_table_unknown", "no table")
    assert issue.code == "reinstatement_table_unknown"
    assert issue.message == f"{rule.location.section}: no table"
    assert issue.source == rule.location
    assert issue.status.value == "provisional"
    assert issue.blocks is False


def test_reversed_span() -> None:
    """First and last dates must be ordered."""
    with pytest.raises(InvalidInputError):
        ReinstatementBackpayEvent(date(2026, 3, 1), date(2026, 2, 1), date(2026, 1, 31))


def _terms_context(level_pay: str, ratio: str = "1") -> "_EventHandlerCtx":
    """Build a real handler context restoring a level paid ``level_pay``.

    Returns:
        The context of the March 2026 run.
    """
    contract = BundledKnowledgeRepository().load_ccnl("universita-aran")
    period = ValidityPeriod(
        valid_from=date(2020, 1, 1), valid_until=None, value=Decimal(level_pay)
    )
    level = contract.level_by_code("COLLABORATORE").model_copy(
        update={
            "base_salary": TimeSeries(periods=(period,)),
            "fixed_allowances": (),
        }
    )
    opening = event_context(
        CompetencePeriod(year=2026, month=3),
        date(2026, 3, 27),
        load_policy_resolver(),
        PolicyContext(year=2026, as_of=date(2026, 3, 1)),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )
    terms = ReinstatementTerms(contract, level, Decimal(ratio))
    return replace(opening, evt_id="back", backpay=terms)


def _span(first: date, last: date, paid: str = "0") -> ReinstatementBackpayEvent:
    return ReinstatementBackpayEvent(date(2026, 3, 10), first, last, Decimal(paid))


def test_the_cent_left_by_one_month_is_carried_to_the_next() -> None:
    """Three months of 100.005 add up to 300.02, not to 300.03."""
    ctx = _terms_context("100.005")
    assert ctx.backpay is not None
    parts, _ = _priced_parts(
        _span(date(2025, 1, 1), date(2025, 3, 31)), ctx, ctx.backpay
    )

    assert [amount for _, amount in parts] == [
        Decimal("100.01"),
        Decimal("100.00"),
        Decimal("100.01"),
    ]


def test_a_part_timer_is_restored_the_share_of_the_hours() -> None:
    """Half of 2,000 for a whole month."""
    ctx = _terms_context("2000", "0.5")
    assert ctx.backpay is not None
    parts, _ = _priced_parts(
        _span(date(2025, 1, 1), date(2025, 1, 31)), ctx, ctx.backpay
    )

    assert parts == [(date(2025, 1, 1), Decimal("1000.00"))]


def test_earlier_payments_are_taken_off_the_oldest_months_first() -> None:
    """1,500 paid of two months of 1,000: 500 left, of February."""
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 2, 28), "1500"), _terms_context("1000")
    )

    assert [(i.item_id, i.amount) for i in effect.items] == [
        ("back_202502", Decimal("500.00"))
    ]
    assert [a.decision.inputs["reference_period"] for a in effect.apart_arrears] == [
        "2025-02"
    ]


def test_the_accounting_of_each_month_adds_up() -> None:
    """The bases of a month join those of the months before."""
    total = EventEffect(
        tfr_delta=Decimal(3), irpef_delta=Decimal(5), apart_inps_delta=Decimal(7)
    )
    _add_arrears(
        total,
        EventEffect(
            tfr_delta=Decimal(11),
            irpef_delta=Decimal(13),
            apart_inps_delta=Decimal(17),
        ),
    )

    assert (total.tfr_delta, total.irpef_delta, total.apart_inps_delta) == (
        Decimal(14),
        Decimal(18),
        Decimal(24),
    )


def test_a_span_past_the_payment_month_names_its_last_day() -> None:
    """April is not over when March is paid."""
    with pytest.raises(InvalidInputError) as error:
        _handle_reinstatement(
            _span(date(2026, 3, 1), date(2026, 4, 1)), _terms_context("1000")
        )

    assert error.value.field == "last_day"


def test_a_contract_without_the_rule_says_so_without_blocking() -> None:
    """The notice is about the arrears and leaves the run payable."""
    ctx = replace(_terms_context("1000"), backpay=None)
    (issue,) = _handle_reinstatement(
        _span(date(2026, 1, 1), date(2026, 1, 31)), ctx
    ).issues

    assert issue.capability == "contract_renewal_arrears"
    assert issue.blocks is False


def test_a_notice_is_about_the_arrears() -> None:
    """The capability of every notice of the handler."""
    issue = _notice(_terms_context("1000"), "reinstatement_overpaid", "x")

    assert issue.capability == "contract_renewal_arrears"
