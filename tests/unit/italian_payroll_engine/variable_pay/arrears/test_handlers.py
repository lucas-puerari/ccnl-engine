"""Arrears issue metadata and the INPS base before final tax assembly."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.event.facade import ArrearsEvent
from italian_payroll_engine.pay_item.facade import CompetencePeriod
from italian_payroll_engine.pay_item.policies import PolicyContext
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.handlers import _handle_arrears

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
