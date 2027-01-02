"""Surtax installment order and context of a run."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast
from unittest.mock import Mock

from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.surtax import rules
from italian_payroll_engine.surtax.obligation.models import (
    SurtaxComponent,
    SurtaxObligation,
    SurtaxPart,
)
from italian_payroll_engine.surtax.rules import RunSurtax, run_surtax
from italian_payroll_engine.surtax.stage.rules import SurtaxOutcome
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun

if TYPE_CHECKING:
    import pytest

    from italian_payroll_engine.amount.types import _AmountsInput

_D = Decimal
_ADVANCE = SurtaxComponent.MUNICIPAL_ADVANCE
_REGIONAL = SurtaxComponent.REGIONAL_BALANCE


def test_conguaglio_skips_current_advance_but_keeps_older_debt() -> None:
    """The current €90 is replaced; €20 old advance and €110 regional stay due."""
    obligations = (
        SurtaxObligation.open(_ADVANCE, 2025, "L840", _D(90)),
        SurtaxObligation.open(_ADVANCE, 2024, "L840", _D(20)),
        SurtaxObligation.open(_REGIONAL, 2025, "IT-34", _D(110)),
    )
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(year=2026),
            position=SimpleNamespace(regione=None, comune_belfiore="L840"),
            opening=SimpleNamespace(shortfall=SimpleNamespace(surtax=_D(15))),
            surtax_obligations=obligations,
            surtax_rules=None,
            conguaglio=True,
            installment_run=InstallmentRun(final=True),
            run_month=12,
            regular_run=True,
        ),
    )
    result = run_surtax(inp, _D(15_000), _D(1000))
    assert result.parts == (
        SurtaxPart(_ADVANCE, 2025, _D(20)),
        SurtaxPart(_REGIONAL, 2025, _D(110)),
    )
    assert (result.due, result.carried_in) == (_D(145), _D(15))
    (unknown,) = (d for d in result.decisions if d.reason_code == "residence_unknown")
    assert unknown.rule_version == "2026"


def test_annual_surtax_reads_the_workers_family(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The table receives the family facts before deciding any dependent provision."""
    household = FamilyComposition()
    table = object()
    outcome = SurtaxOutcome()
    compute = Mock(return_value=outcome)
    monkeypatch.setattr(rules, "compute_surtax", compute)
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(year=2026),
            position=SimpleNamespace(
                regione="IT-34", comune_belfiore="L840", family_composition=household
            ),
            opening=SimpleNamespace(shortfall=SimpleNamespace(surtax=_D(0))),
            surtax_obligations=(),
            surtax_rules=table,
            conguaglio=False,
        ),
    )
    assert run_surtax(inp, _D(15_000), _D(1000)).annual == outcome
    compute.assert_called_once_with(
        _D(15_000),
        table,
        regione="IT-34",
        comune_belfiore="L840",
        irpef_due=_D(1000),
        at_conguaglio=False,
        family_composition=household,
    )


def test_allocate_pays_carried_surtax_then_the_matching_advance() -> None:
    """€50 pays €10 carried, €15 older advance and €25 current advance."""
    old = SurtaxPart(_ADVANCE, 2025, _D(15))
    current = SurtaxPart(_ADVANCE, 2026, _D(30))
    regional = SurtaxPart(_REGIONAL, 2026, _D(20))
    run = RunSurtax(parts=(old, current, regional), carried_in=_D(10))
    assert run.allocate(_D(50)) == (
        (None, _D(10)),
        (old, _D(15)),
        (current, _D(25)),
        (regional, _D(0)),
    )
    assert run.advance_withheld(_D(50), 2026) == _D(25)
    assert run.advance_withheld(_D(50), 2027).is_zero()


def test_an_extra_month_run_posts_no_installment_and_keeps_the_debt() -> None:
    """The €110 regional balance of 2025 waits for the next regular run."""
    obligation = SurtaxObligation.open(_REGIONAL, 2025, "IT-34", _D(110))
    inp = cast(
        "_AmountsInput",
        SimpleNamespace(
            rules=SimpleNamespace(year=2026),
            surtax_obligations=(obligation,),
            conguaglio=False,
            installment_run=InstallmentRun(),
            run_month=6,
            regular_run=False,
        ),
    )

    assert rules._installments(inp) == ([], [obligation], [])
