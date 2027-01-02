"""Sign, period boundaries and missing-fact regression cases for past pay."""

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.handlers import EventEffect
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.loaders import load_policy_resolver
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.request.events.validators import (
    reinstatement_overlap_errors,
)
from italian_payroll_engine.repository.ports import BundledKnowledgeRepository
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from italian_payroll_engine.variable_pay.reinstatement.handlers import (
    ReinstatementTerms,
    _handle_reinstatement,
    _months,
    _notice,
    _priced_parts,
)
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


def test_invalid_paid() -> None:
    """Amounts must be nonnegative; no negative deductions."""
    with pytest.raises(InvalidInputError):
        ReinstatementBackpayEvent(
            date(2026, 3, 1), date(2026, 1, 1), date(2026, 1, 31), Decimal(-1)
        )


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

    # A missing table does not erase the next fixed allowance: 1,949.99 + 50.
    known = Allowance(
        code="fixed",
        description="Fixed monthly allowance",
        monthly=TimeSeries(
            periods=(
                ValidityPeriod(
                    valid_from=date(2026, 1, 1), valid_until=None, value=Decimal(50)
                ),
            )
        ),
        reinstatement_relevant=True,
    )
    mixed = level.model_copy(
        update={"fixed_allowances": (*level.fixed_allowances, known)}
    )
    terms = ReinstatementTerms(contract, mixed)
    parts, issues = _priced_parts(
        event, replace(_terms_context("1949.99"), backpay=terms), terms
    )
    assert parts == [(date(2026, 1, 1), Decimal("1999.99"))]
    assert [issue.code for issue in issues] == ["reinstatement_table_unknown"]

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


def _restored(effect: EventEffect) -> list[Decimal]:
    return [i.amount for i in effect.items]


def test_the_cent_left_by_one_month_is_carried_to_the_next() -> None:
    """Three months of 100.005 add up to 300.02, not to 300.03."""
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 3, 31)), _terms_context("100.005")
    )

    assert _restored(effect) == [
        Decimal("100.01"),
        Decimal("100.00"),
        Decimal("100.01"),
    ]


def test_a_part_timer_is_restored_the_share_of_the_hours() -> None:
    """Half of 2,000 for a whole month."""
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 1, 31)), _terms_context("2000", "0.5")
    )

    assert _restored(effect) == [Decimal("1000.00")]


def test_what_was_paid_is_taken_off_the_month() -> None:
    """400 paid of a month of 1,000: 600 left, of January."""
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 1, 31), "400"), _terms_context("1000")
    )

    assert _restored(effect) == [Decimal("600.00")]
    assert [a.decision.inputs["reference_period"] for a in effect.apart_arrears] == [
        "2025-01"
    ]

    # 1,400 first clears January, then leaves 600 of February and all of March.
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 3, 31), "1400"), _terms_context("1000")
    )
    assert _restored(effect) == [Decimal(600), Decimal(1000)]
    assert [a.decision.inputs["reference_period"] for a in effect.apart_arrears] == [
        "2025-02",
        "2025-03",
    ]


def test_an_unpriced_month_is_omitted_but_a_later_month_is_paid() -> None:
    """The controlled table starts in January 2020; only January earns 1,000."""
    effect = _handle_reinstatement(
        _span(date(2019, 12, 1), date(2020, 1, 31)), _terms_context("1000")
    )

    assert _restored(effect) == [Decimal(1000)]
    (arrear,) = effect.apart_arrears
    assert arrear.decision.inputs["reference_period"] == "2020-01"
    (issue,) = (i for i in effect.issues if i.code == "reinstatement_table_unknown")
    assert issue.blocks is False
    assert issue.message.endswith(
        "no salary table for 2019-12; this month is not priced"
    )


def test_an_unknown_offset_withholds_an_otherwise_priced_month() -> None:
    """January has a known 1,000 salary, but the prior payment must be stated."""
    event = replace(_span(date(2026, 1, 1), date(2026, 1, 31)), already_paid=None)

    effect = _handle_reinstatement(event, _terms_context("1000"))

    assert _restored(effect) == []
    assert not effect.apart_arrears
    (issue,) = effect.issues
    assert (issue.code, issue.blocks) == ("reinstatement_paid_unknown", False)
    assert issue.message.endswith(
        "state already_paid for the span before backpay can be settled"
    )


def test_prior_months_carry_the_same_deduction_group() -> None:
    """Two prior months at 1,000 each share one pool of 120 in unused deductions."""
    event = replace(
        _span(date(2025, 11, 1), date(2025, 12, 31)),
        separate_tax_rate=Decimal("0.23"),
        unused_deductions=Decimal(120),
    )

    effect = _handle_reinstatement(event, _terms_context("1000"))

    assert _restored(effect) == [Decimal(1000), Decimal(1000)]
    assert [
        (a.decision.inputs["reference_period"], a.deduction_group, a.unused_deductions)
        for a in effect.apart_arrears
    ] == [
        ("2025-11", "back", Decimal(120)),
        ("2025-12", "back", Decimal(120)),
    ]
    assert [a.rate for a in effect.apart_arrears] == [Decimal("0.23")] * 2
    assert not effect.issues


def test_undeclared_deductions_are_not_treated_as_zero() -> None:
    """A known separate rate does not settle whether deductions were used."""
    event = replace(
        _span(date(2025, 12, 1), date(2025, 12, 31)),
        separate_tax_rate=Decimal("0.23"),
    )

    effect = _handle_reinstatement(event, _terms_context("1000"))

    (arrear,) = effect.apart_arrears
    assert arrear.unused_deductions is None
    (issue,) = effect.issues
    assert issue.code == "arrears_unused_deductions_unknown"


def test_the_accounting_of_each_month_adds_up() -> None:
    """Two months of 2025 are taxed apart, two of 2026 with the pay of the year."""
    effect = _handle_reinstatement(
        _span(date(2025, 11, 1), date(2026, 2, 28)), _terms_context("1000")
    )

    assert (effect.tfr_delta, effect.irpef_delta, effect.apart_inps_delta) == (
        Decimal(4000),
        Decimal(2000),
        Decimal(2000),
    )
    assert effect.inps_delta == Decimal(4000)
    # Each month's posting must point to a distinct pay item for that month.
    item_ids = ["back_202511", "back_202512", "back_202601", "back_202602"]
    assert [item.item_id for item in effect.items] == item_ids
    assert [intent.source_item_id for intent in effect.intents] == item_ids


def test_a_span_can_end_in_the_payment_month() -> None:
    """March backpay is allowed in March; one covered day earns 3,100 / 31."""
    effect = _handle_reinstatement(
        _span(date(2026, 3, 1), date(2026, 3, 1)), _terms_context("3100")
    )

    assert _restored(effect) == [Decimal(100)]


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


def test_a_notice_of_the_rule_is_about_the_arrears() -> None:
    """1,500 paid of a month of 1,000 is noticed on the same capability."""
    (issue,) = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 1, 31), "1500"), _terms_context("1000")
    ).issues

    assert issue.code == "reinstatement_overpaid"
    assert issue.capability == "contract_renewal_arrears"


def test_an_exact_offset_is_not_an_overpayment() -> None:
    """A month of 1,000 already paid in full needs no payment or notice."""
    effect = _handle_reinstatement(
        _span(date(2025, 1, 1), date(2025, 1, 31), "1000"), _terms_context("1000")
    )

    assert not effect.items
    assert not effect.issues
