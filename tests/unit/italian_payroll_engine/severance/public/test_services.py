"""Gross reductions under the public TFR at INPS."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.event.total.handlers import _EventTotals
from italian_payroll_engine.extra_month.settlement.services import ExtraMonthSettlement
from italian_payroll_engine.inputs import (
    ContributableHours,
    EmploymentPeriod,
    PublicEndOfService,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.policies import PolicyResolver, _Rule
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.severance.public.services import public_tfr_reduction
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_ZERO = Decimal(0)


def _public_context(
    regime: PublicEndOfService = PublicEndOfService.TFR_INPS,
    kind: RunKind = RunKind.REGULAR,
) -> RunContext:
    """Use ENPAS for the requested public regime and run kind.

    Returns:
        A context with €2,600 of pay before event adjustments.
    """
    month = 1 if kind is RunKind.REGULAR else 12
    ctx = settlement_context(
        ccnl_id="funzioni-centrali-aran",
        level="FUNZIONARI",
        month=month,
        period=EmploymentPeriod(
            date(2000 if regime is PublicEndOfService.TFS else 2025, 1, 1)
        ),
        run=PayrollRun(run_kind=kind, month=month, year=2026),
        public_end_of_service=regime,
    )
    return replace(ctx, chain=MonthlyPayChain(Decimal(2600), _ZERO, ()))


def _totals(*, tfr: int = 0, tfr_only_lost: int = 0, irpef: int = 0) -> _EventTotals:
    """Isolate the event adjustments used by the reduction.

    Returns:
        Event totals with all unrelated amounts set to zero.
    """
    return _EventTotals(
        inps_base=_ZERO,
        tfr_base=Decimal(tfr),
        irpef_base=Decimal(irpef),
        fringe_value=_ZERO,
        fringe_inps=_ZERO,
        fringe_irpef=_ZERO,
        substitute_base=_ZERO,
        tfr_only_lost=Decimal(tfr_only_lost),
    )


@pytest.mark.parametrize(
    ("withholding", "expected_amount", "expected_bases"),
    [(0, -48, (-48, -48, 0)), (-2597, -3, (0, 0, -3))],
    ids=["common-tfr-pay", "wage-cap"],
)
def test_reduction_uses_remaining_tfr_only_pay_and_available_taxable_wages(
    withholding: int, expected_amount: int, expected_bases: tuple[int, int, int]
) -> None:
    """The reduction is (2,600 + 100 - (400 - 100)) x 80% x 2.5% = €48.

    If the period has only €2,600 minus €2,597 available, it is €3.
    Alternative policy axes show which bases follow the chosen policy.
    """
    ctx = replace(_public_context(), tfr_only_pay=Decimal(400))
    policy_id = "it/deduction/public_tfr_reduction"
    if not withholding:
        policy_id = "test/reduction"
        ctx = replace(
            ctx,
            resolver=PolicyResolver([
                _Rule(
                    policy_id=policy_id,
                    policy_version="1",
                    kinds=("public_tfr_reduction",),
                    effective_from=date(2026, 1, 1),
                    effective_until=None,
                    tax="exempt",
                    contribution="included",
                    tfr="included",
                    cost="employee_cash",
                    legal_basis="Test policy for base allocation",
                )
            ]),
        )

    result = public_tfr_reduction(
        ctx, _totals(tfr=100, tfr_only_lost=100, irpef=withholding)
    )

    assert (result.inps_base, result.tfr_base, result.irpef_base) == tuple(
        map(Decimal, expected_bases)
    )
    (item,) = result.items
    assert item.amount == Decimal(expected_amount)
    assert item.quantity == Decimal(1)
    assert item.source == "DPCM 20 dicembre 1999 art. 1 c. 3"
    (entry,) = result.entries
    assert entry.pay_item_id == item.item_id
    assert entry.account is AccountKind.CASH_EARNINGS
    assert entry.amount == item.amount
    assert entry.policy_decision_id == policy_id


@pytest.mark.parametrize(
    ("regime", "kind", "irpef"),
    [
        (PublicEndOfService.TFS, RunKind.REGULAR, 0),
        (PublicEndOfService.TFR_INPS, RunKind.REGULAR, -2600),
        (PublicEndOfService.TFR_INPS, RunKind.THIRTEENTH, 0),
        (None, RunKind.REGULAR, 0),
    ],
    ids=["tfs", "no-wages", "enpas-thirteenth", "domestic-no-inps-rates"],
)
def test_nothing_is_reduced_without_eligible_pay(
    regime: PublicEndOfService | None, kind: RunKind, irpef: int
) -> None:
    """No reduction without wages, the public TFR regime or an eligible base.

    For ENPAS, the tredicesima is excluded from the base (DPR 1032/1973).
    """
    ctx = (
        settlement_context(
            ccnl_id="lavoro-domestico-convivente",
            level="BS",
            weekly_hours=WeeklyHours(Decimal(54)),
            contributable_hours=ContributableHours(Decimal(234)),
        )
        if regime is None
        else _public_context(regime, kind)
    )

    assert public_tfr_reduction(ctx, _totals(irpef=irpef)) == ExtraMonthSettlement()
