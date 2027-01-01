"""The surtax of a run: its installments and what the conguaglio settles."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.period.step.input.services import amounts_input
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
)
from italian_payroll_engine.surtax.rules import run_surtax
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput


@pytest.fixture(scope="module")
def inp() -> _AmountsInput:
    """Give the inputs of a March run of a resident of Rome.

    Returns:
        The input, with no surtax obligation and no surtax table.
    """
    ctx = run_context()
    found = amounts_input(
        ctx, run_events(ctx).totals, None, None, ivs_ceiling_applies=False
    )
    position = replace(found.position, regione="IT-62", comune_belfiore="H501")
    return replace(found, position=position)


def test_an_obligation_keeps_running_after_its_installment(
    inp: _AmountsInput,
) -> None:
    """A saldo of 2025 of 110.00 over 11 months withholds 10.00 in March."""
    obligation = SurtaxObligation.open(
        SurtaxComponent.MUNICIPAL_BALANCE, 2025, "H501", Decimal(110)
    )

    run = run_surtax(
        replace(inp, surtax_obligations=(obligation,)), Decimal(30_000), Decimal(5000)
    )

    assert run.due == Decimal(10)
    (left,) = run.obligations
    assert left.plan.original_amount == Decimal(110)
    assert left.plan.installments_posted == 1
    assert run.all_decisions == run.decisions
    assert run.issues == ()


def test_the_conguaglio_defers_the_surtax_of_the_year(inp: _AmountsInput) -> None:
    """Nothing withheld yet: both saldi whole, and 30% as the next acconto."""
    rules = load_surtax_rules(2026)
    closing = replace(inp, conguaglio=True, surtax_rules=rules)

    run = run_surtax(closing, Decimal(30_000), Decimal(5000))

    assert run.annual.regional > 0
    assert run.annual.municipal > 0
    owed = {o.component: o.plan.original_amount for o in run.obligations}
    assert owed == {
        SurtaxComponent.REGIONAL_BALANCE: run.annual.regional,
        SurtaxComponent.MUNICIPAL_BALANCE: run.annual.municipal,
        SurtaxComponent.MUNICIPAL_ADVANCE: (
            run.annual.municipal * rules.comunale_advance_fraction
        ).quantize(Decimal("0.01")),
    }
    assert run.all_decisions == run.annual.decisions + run.decisions
    assert run.refund == Decimal(0)
