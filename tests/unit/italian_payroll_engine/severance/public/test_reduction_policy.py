"""The public TFR reduction carries its payroll policy to the ledger."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

import pytest

from italian_payroll_engine.extra_month.settlement.services import (
    ExtraMonthSettlement,
)
from italian_payroll_engine.inputs import (
    PublicEndOfService,
)
from italian_payroll_engine.pay_item.policies import (
    ContributionAxis,
    PolicyContext,
    TaxAxis,
    TfrAxis,
)
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.period.services import bundled_policies
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.severance.public.services import public_tfr_reduction

if TYPE_CHECKING:
    from italian_payroll_engine.event.total.handlers import _EventTotals
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize(
    ("withholding", "expected"),
    [(0, (-46, -46, 0)), (-97, (0, 0, -3))],
)
def test_reduction_uses_remaining_tfr_only_pay_and_available_taxable_wages(
    withholding: int, expected: tuple[int, int, int]
) -> None:
    """€2,600 less (€400 minus €100) gives €2,300 x 80% x 2.5% = €46.

    If the period has only €100 minus €97 available, the reduction is €3.
    Synthetic policy axes verify where each signed amount is returned.
    """
    day = date(2026, 1, 27)
    policy = PolicyContext(2026, day)
    original = bundled_policies().resolve("public_tfr_reduction", policy)
    assert original is not None
    resolution = (
        original
        if withholding
        else replace(
            original,
            contribution=ContributionAxis.INCLUDED,
            tfr=TfrAxis.INCLUDED,
            tax=TaxAxis.EXEMPT,
        )
    )
    rates = SimpleNamespace(
        base_share=Decimal("0.80"), tfs_employee_rate=Decimal("0.025")
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(public_end_of_service=PublicEndOfService.TFR_INPS),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(inps=SimpleNamespace(end_of_service=rates)),
                tctx=SimpleNamespace(payment=day),
            ),
            tfr_only_pay=Decimal(400),
            tfr_pay=Decimal(2600),
            monthly_gross=Decimal(100),
            run_kind=RunKind.REGULAR,
            run_id="run",
            cp=CompetencePeriod(year=2026, month=1),
            resolver=SimpleNamespace(resolve=Mock(return_value=resolution)),
            policy_context=policy,
        ),
    )
    totals = cast(
        "_EventTotals",
        SimpleNamespace(
            tfr_only_lost=Decimal(100),
            tfr_base=Decimal(0),
            irpef_base=Decimal(withholding),
        ),
    )

    result = public_tfr_reduction(ctx, totals)

    assert (result.inps_base, result.tfr_base, result.irpef_base) == tuple(
        map(Decimal, expected)
    )
    assert result.items[0].amount == (Decimal(-3) if withholding else Decimal(-46))


@pytest.mark.parametrize(
    ("regime", "irpef_base"),
    [(PublicEndOfService.TFS, 0), (PublicEndOfService.TFR_INPS, -100)],
    ids=["another-regime", "no-wages-left"],
)
def test_nothing_is_reduced_outside_the_tfr_or_without_wages(
    regime: PublicEndOfService, irpef_base: int
) -> None:
    """Only the TFR at INPS reduces the gross, and only out of wages paid.

    The base is 2,600 x 80% = 2,080; the wages of the month are 100, less 100.
    """
    rates = SimpleNamespace(
        base_share=Decimal("0.80"), tfs_employee_rate=Decimal("0.025")
    )
    ctx = cast(
        "RunContext",
        SimpleNamespace(
            request=SimpleNamespace(public_end_of_service=regime),
            contract=SimpleNamespace(
                year_rules=SimpleNamespace(inps=SimpleNamespace(end_of_service=rates))
            ),
            tfr_only_pay=Decimal(0),
            tfr_pay=Decimal(2600),
            monthly_gross=Decimal(100),
            run_kind=RunKind.REGULAR,
        ),
    )
    totals = cast(
        "_EventTotals",
        SimpleNamespace(
            tfr_only_lost=Decimal(0),
            tfr_base=Decimal(0),
            irpef_base=Decimal(irpef_base),
        ),
    )

    assert public_tfr_reduction(ctx, totals) == ExtraMonthSettlement()
