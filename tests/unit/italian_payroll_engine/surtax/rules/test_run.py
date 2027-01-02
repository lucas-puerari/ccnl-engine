"""The surtax of a run: its installments and what the conguaglio settles."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import (
    TaxYtd,
    WithholdingShortfall,
)
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.period.step.input.services import amounts_input
from italian_payroll_engine.period.step.services import run_events
from italian_payroll_engine.run.models import PayrollRun, RunKind
from italian_payroll_engine.surtax.loaders import load_surtax_rules
from italian_payroll_engine.surtax.models import SurtaxRules
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
    SurtaxPart,
)
from italian_payroll_engine.surtax.rules import run_surtax
from italian_payroll_engine.surtax.table.models import RegionaleEntry
from italian_payroll_engine.types import Bracket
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


def test_regular_run_with_tables_withholds_only_opening_debt(
    inp: _AmountsInput,
) -> None:
    """The tables defer annual assessment, not the €10 installment or €7 arrears."""
    component = SurtaxComponent.MUNICIPAL_BALANCE
    obligation = SurtaxObligation.open(component, 2025, "H501", Decimal(110))
    opening = replace(inp.opening, shortfall=WithholdingShortfall(surtax=Decimal(7)))
    current = replace(
        inp,
        opening=opening,
        surtax_obligations=(obligation,),
        surtax_rules=load_surtax_rules(2026),
    )

    run = run_surtax(current, Decimal(30_000), Decimal(5000))

    assert run.parts == (SurtaxPart(component, 2025, Decimal(10)),)
    assert run.carried_in == Decimal(7)
    assert run.refund == Decimal(0)
    assert [(d.reason_code, d.amount) for d in run.annual.decisions] == [
        ("determined_at_conguaglio", Decimal(0)),
        ("determined_at_conguaglio", Decimal(0)),
    ]
    (remaining,) = run.obligations
    assert remaining.plan.residual == Decimal(100)
    assert [(d.reason_code, d.amount) for d in run.decisions] == [
        ("installment_posted", Decimal(10)),
    ]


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


def test_the_conguaglio_counts_what_was_withheld_and_keeps_what_runs(
    inp: _AmountsInput,
) -> None:
    """Acconto 20 and 15 of an earlier payer come off the saldi of the year.

    The saldo of 2025 still posts its 10.00 and survives next to the new
    obligations; 7.00 not withheld earlier are carried in.
    """
    rules = load_surtax_rules(2026)
    old = SurtaxObligation.open(
        SurtaxComponent.MUNICIPAL_BALANCE, 2025, "H501", Decimal(110)
    )
    opening = replace(
        inp.opening,
        tax=TaxYtd(surtax=Decimal(20), municipal_advance=Decimal(20)),
        shortfall=WithholdingShortfall(surtax=Decimal(7)),
    )
    closing = replace(
        inp,
        conguaglio=True,
        surtax_rules=rules,
        surtax_obligations=(old,),
        opening=opening,
        prior=replace(inp.prior, regional_surtax=Decimal(15)),
    )

    run = run_surtax(closing, Decimal(30_000), Decimal(5000))

    assert run.carried_in == Decimal(7)
    assert run.due == Decimal(17)
    assert [p.amount for p in run.parts] == [Decimal(10)]
    owed = {(o.component, o.tax_year): o.plan.original_amount for o in run.obligations}
    assert owed[SurtaxComponent.MUNICIPAL_BALANCE, 2025] == Decimal(110)
    assert owed[SurtaxComponent.MUNICIPAL_BALANCE, 2026] == run.annual.municipal - 20
    assert owed[SurtaxComponent.REGIONAL_BALANCE, 2026] == run.annual.regional - 15
    assert run.conguaglio.obligations
    assert set(run.conguaglio.decisions) <= set(run.decisions)


def test_final_run_withholds_the_current_year_surtax() -> None:
    """The last run withholds 1% of €10,000 immediately instead of deferring it."""
    ctx = run_context(
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, 27)),
        run=PayrollRun(RunKind.TERMINATION, month=3, year=2026),
    )
    inp = amounts_input(
        ctx, run_events(ctx).totals, None, None, ivs_ceiling_applies=False
    )
    position = replace(inp.position, regione="IT-62")
    tables = SurtaxRules(
        year=2026,
        regionale={
            "Lazio": RegionaleEntry(
                brackets=(Bracket(up_to=None, rate=Decimal("0.01")),)
            )
        },
        comunale={},
    )

    run = run_surtax(
        replace(inp, position=position, surtax_rules=tables),
        Decimal(10_000),
        Decimal(1000),
    )

    assert run.parts == (
        SurtaxPart(SurtaxComponent.REGIONAL_BALANCE, 2026, Decimal(100)),
    )
    assert run.obligations == ()
    assert run.conguaglio.regional_settled == Decimal(100)
