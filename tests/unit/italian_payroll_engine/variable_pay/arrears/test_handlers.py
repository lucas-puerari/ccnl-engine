"""Arrears issue metadata and the INPS base before final tax assembly."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.event.facade import ArrearsEvent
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
