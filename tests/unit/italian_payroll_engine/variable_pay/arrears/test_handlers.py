"""Arrears issue metadata and the INPS base before final tax assembly."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import ArrearsEvent
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.handlers import (
    _handle_arrears,
    _reason,
)
from italian_payroll_engine.variable_pay.benefit.handlers import fringe_threshold_of
from italian_payroll_engine.variable_pay.loaders import load_variable_pay_rules
from tests.unit.italian_payroll_engine.event.builders import event_context

if TYPE_CHECKING:
    from italian_payroll_engine.event.handlers import _EventHandlerCtx


@pytest.fixture
def arrears_context() -> _EventHandlerCtx:
    """Use the bundled policy for an April 2026 arrears payment.

    Returns:
        The event context with an arrears item identifier.
    """
    day = date(2026, 4, 27)
    return replace(
        event_context(
            CompetencePeriod(year=2026, month=4),
            day,
            bundled_policies(),
            PolicyContext(2026, day),
            fringe_threshold_of(
                load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
            ),
        ),
        evt_id="arrears",
    )


@pytest.mark.parametrize(
    ("reference", "rate", "award", "facts"),
    [
        (None, None, False, ("reference_period", "net_income_biennio")),
        (PeriodId(2025, 11), Decimal("0.22"), False, ("unused_deductions",)),
        (None, Decimal("0.22"), True, ()),
    ],
)
def test_arrears_report_missing_facts_at_their_own_capability(
    reference: PeriodId | None,
    rate: Decimal | None,
    award: bool,
    facts: tuple[str, ...],
) -> None:
    """The €480 payment enters INPS even when its separate tax needs facts."""
    day = date(2026, 4, 27)
    ctx = cast(
        "_EventHandlerCtx",
        SimpleNamespace(
            tax_year=2026,
            evt_id="arrears",
            cp=CompetencePeriod(year=2026, month=4),
            payment_date=day,
            resolver=bundled_policies(),
            context=PolicyContext(2026, day),
            worker_facts=SimpleNamespace(arrears_rate=None),
        ),
    )
    effect = _handle_arrears(
        ArrearsEvent(
            day,
            Decimal(480),
            reference_period=reference,
            separate_tax_rate=rate,
            on_termination=award,
        ),
        ctx,
    )
    assert effect.inps_delta == effect.apart_inps_delta == Decimal(480)
    assert tuple(issue.fact for issue in effect.issues) == facts
    assert all(
        (issue.capability, issue.status)
        == ("contract_renewal_arrears", CalculationStatus.INCOMPLETE)
        for issue in effect.issues
    )
    (apart,) = effect.apart_arrears
    if award:
        assert apart.rate == Decimal("0.22")
        assert apart.decision.status is CalculationStatus.FINAL


@pytest.mark.parametrize("reference", [PeriodId(2027, 1), PeriodId(2027, 12)])
def test_a_reference_after_the_tax_year_is_refused(reference: PeriodId) -> None:
    """The reference may be in the tax year or earlier, never a future tax year."""
    assert _reason(PeriodId(2025, 12), 2026, "arrears") == "separate_taxation"
    assert _reason(PeriodId(2026, 12), 2026, "arrears") == "ordinary_taxation"
    with pytest.raises(InvalidInputError) as error:
        _reason(reference, 2026, "arrears")

    assert (error.value.field, error.value.feature) == (
        "ArrearsEvent.reference_period",
        "contract_renewal_arrears",
    )
    assert (
        str(error.value)
        == f"ArrearsEvent arrears refers to 2027-{reference.month:02}, "
        "after the tax year 2026 of the run"
    )


def test_an_award_without_the_tfr_rate_leaves_a_blocking_tax_fact() -> None:
    """Art. 19(c)(2): the separate rate of a termination award is the TFR rate."""
    day = date(2026, 4, 27)
    ctx = event_context(
        CompetencePeriod(year=2026, month=4),
        day,
        bundled_policies(),
        PolicyContext(2026, day),
        fringe_threshold_of(
            load_variable_pay_rules(2026).fringe_benefit, 2026, with_children=False
        ),
    )

    effect = _handle_arrears(ArrearsEvent(day, Decimal(480), on_termination=True), ctx)

    assert effect.inps_delta == effect.apart_inps_delta == Decimal(480)
    (apart,) = effect.apart_arrears
    assert apart.rate is None
    assert apart.decision.status is CalculationStatus.INCOMPLETE
    (issue,) = effect.issues
    assert (issue.code, issue.blocks) == ("termination_award_rate_unknown", True)
    assert issue.message.endswith("state ArrearsEvent.separate_tax_rate")
    assert issue.capability == "contract_renewal_arrears"
    assert issue.status is CalculationStatus.INCOMPLETE


@pytest.mark.parametrize("reference_year", [2025, 2026])
def test_arrears_post_one_gross_cash_item_under_the_arrears_policy(
    arrears_context: _EventHandlerCtx, reference_year: int
) -> None:
    """Both ordinary and separately taxed arrears are paid as one cash item."""
    event = ArrearsEvent(
        arrears_context.payment_date,
        Decimal(10),
        reference_period=PeriodId(reference_year, 1),
    )

    effect = _handle_arrears(event, arrears_context)

    (item,) = effect.items
    assert (item.quantity, item.amount) == (Decimal(1), Decimal(10))
    (intent,) = effect.intents
    assert intent.source_item_id == item.item_id == "arrears"
    assert (intent.account, intent.amount) == (AccountKind.CASH_EARNINGS, Decimal(10))
    assert intent.policy_decision_id == "it/earning/arrears"


@pytest.mark.parametrize("reference_year", [2025, 2026])
@pytest.mark.parametrize(
    ("in_tfr_base", "expected"), [(True, Decimal(10)), (False, Decimal(0))]
)
def test_arrears_follow_the_underlying_pays_tfr_treatment(
    arrears_context: _EventHandlerCtx,
    reference_year: int,
    in_tfr_base: bool,
    expected: Decimal,
) -> None:
    """Art. 2120 c. 2 c.c.: do not accrue TFR on arrears of excluded pay."""
    event = ArrearsEvent(
        arrears_context.payment_date,
        Decimal(10),
        reference_period=PeriodId(reference_year, 1),
        in_tfr_base=in_tfr_base,
    )

    assert _handle_arrears(event, arrears_context).tfr_delta == expected


@pytest.mark.parametrize("included", [True, False])
def test_recovery_reverses_cash_and_ordinary_bases_without_separate_tax(
    arrears_context: _EventHandlerCtx,
    included: bool,
) -> None:
    """An exact March overpayment of €90.01 is reversed in April."""
    event = ArrearsEvent(
        arrears_context.payment_date,
        Decimal("90.01"),
        reference_period=PeriodId(2026, 3),
        in_tfr_base=included,
        recover_overpayment=True,
    )

    effect = _handle_arrears(event, arrears_context)

    expected = Decimal("-90.01")
    (item,) = effect.items
    (intent,) = effect.intents
    (decision,) = effect.decisions
    assert item.amount == intent.amount == decision.amount == expected
    assert intent.account is AccountKind.CASH_EARNINGS
    assert effect.inps_delta == effect.irpef_delta == expected
    assert effect.tfr_delta == (expected if included else 0)
    assert effect.apart_inps_delta == 0
    assert effect.apart_arrears == ()
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "gross_pay_recovery"
    assert decision.inputs["reference_period"] == "2026-03"


def test_arrears_of_the_tax_year_enter_the_ordinary_bases(
    arrears_context: _EventHandlerCtx,
) -> None:
    """Art. 51 c. 1 TUIR: the whole €10 is ordinary income of the run."""
    event = ArrearsEvent(
        arrears_context.payment_date,
        Decimal(10),
        reference_period=PeriodId(2026, 1),
    )

    effect = _handle_arrears(event, arrears_context)

    assert effect.inps_delta == effect.irpef_delta == Decimal(10)
    assert effect.apart_inps_delta == Decimal(0)
    assert effect.apart_arrears == ()
    (decision,) = effect.decisions
    assert decision.status is CalculationStatus.FINAL
    assert decision.reason_code == "ordinary_taxation"
    assert decision.amount == Decimal(10)
    assert decision.rule_version == "2026"
    assert decision.inputs == {
        "tax_year": "2026",
        "reference_period": "2026-01",
        "amount": Decimal(10),
    }


@pytest.mark.parametrize(
    (
        "reference",
        "caller_rate",
        "expected_reference",
        "expected_rate",
        "source",
        "status",
    ),
    [
        (
            PeriodId(2025, 11),
            None,
            "2025-11",
            Decimal("0.23"),
            "biennio",
            CalculationStatus.FINAL,
        ),
        (
            PeriodId(2025, 11),
            Decimal("0.22"),
            "2025-11",
            Decimal("0.22"),
            "caller",
            CalculationStatus.FINAL,
        ),
        (
            None,
            Decimal("0.22"),
            "unknown",
            Decimal("0.22"),
            "caller",
            CalculationStatus.INCOMPLETE,
        ),
    ],
)
def test_separate_arrears_carry_the_rate_and_declared_deductions_forward(
    arrears_context: _EventHandlerCtx,
    reference: PeriodId | None,
    caller_rate: Decimal | None,
    expected_reference: str,
    expected_rate: Decimal,
    source: str,
    status: CalculationStatus,
) -> None:
    """Use the caller's rate first; a rate cannot settle an unstated reference."""
    ctx = replace(
        arrears_context,
        worker_facts=replace(
            arrears_context.worker_facts, arrears_rate=Decimal("0.23")
        ),
    )
    event = ArrearsEvent(
        ctx.payment_date,
        Decimal(10),
        reference_period=reference,
        separate_tax_rate=caller_rate,
        unused_deductions=Decimal(1),
    )

    effect = _handle_arrears(event, ctx)

    (apart,) = effect.apart_arrears
    assert apart.policy_id == "it/earning/arrears"
    assert (apart.rate, apart.unused_deductions) == (expected_rate, Decimal(1))
    assert apart.decision.status is status
    assert apart.decision.amount is None  # The tax waits for the run's contributions.
    assert apart.decision.inputs == {
        "tax_year": "2026",
        "reference_period": expected_reference,
        "amount": Decimal(10),
        "separate_tax_rate": expected_rate,
        "rate_source": source,
        "unused_deductions": Decimal(1),
    }
