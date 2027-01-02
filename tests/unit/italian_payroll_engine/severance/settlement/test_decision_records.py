"""Direct checks of the TFR payout and withholding decision records."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.sector.loaders import load_year_rules
from italian_payroll_engine.severance.settlement.decision.services import (
    _issue,
    _location,
    _payout_decision,
    _ruleset_name,
    _tax_decision,
)
from italian_payroll_engine.severance.settlement.gap.models import _FUND_UNKNOWN
from italian_payroll_engine.severance.settlement.services import TfrSettlement
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.mark.parametrize("identified", [False, True])
def test_payout_decision_preserves_tax_identity_source_and_amount(
    *, identified: bool
) -> None:
    """The same €1,100 payout retains the tax rule's source in either mode."""
    rules = load_year_rules(2026, TaxSector.INDUSTRIA, 20)
    source = present(present(rules.tfr.provenance).location)
    identity = present(rules.ruleset).model_copy(
        update={"id": "tax/example", "version": "example-release"}
    )
    rules = rules.model_copy(update={"ruleset": identity if identified else None})
    ctx = cast(
        "RunContext", SimpleNamespace(contract=SimpleNamespace(year_rules=rules))
    )

    result = _payout_decision(ctx, TfrSettlement(Decimal(1100), None))

    expected = (
        ("tax/example:tfr", "example-release")
        if identified
        else ("tax/2026:tfr", "2026")
    )
    assert (result.rule, result.rule_version) == expected
    assert result.source == source
    assert (result.status, result.amount) == (CalculationStatus.FINAL, Decimal(1100))


@pytest.mark.parametrize("mode", ["identified", "fallback", "absent"])
def test_tax_decision_version_uses_the_run_year_only_without_a_ruleset(
    mode: str,
) -> None:
    """The €253 tax record uses version metadata or the fiscal year fallback."""
    ctx = settlement_context()
    year = ctx.contract.year_rules
    rules = present(year.tfr_settlement)
    source = present(present(rules.reference_income.provenance).location)
    identity = present(rules.ruleset).model_copy(
        update={
            "id": "tax/settlement-example",
            "version": "settlement-release",
        }
    )
    rules = rules.model_copy(
        update={"ruleset": identity if mode == "identified" else None}
    )
    year = year.model_copy(
        update={"tfr_settlement": rules if mode != "absent" else None}
    )
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))

    result = _tax_decision(ctx, TfrSettlement(Decimal(1100), None, tax=Decimal(253)))

    expected = (
        ("tax/settlement-example:reference_income", "settlement-release")
        if mode == "identified"
        else ("tax/2026/tfr-settlement:reference_income", "2026")
    )
    assert (result.rule, result.rule_version, result.amount) == (
        *expected,
        Decimal(253),
    )
    assert _ruleset_name(ctx) == expected[0].removesuffix(":reference_income")
    assert result.source == (None if mode == "absent" else source)


@pytest.mark.parametrize(
    ("caller_rate", "reason", "tax"),
    [
        (None, "average_rate", Decimal(23)),
        (Decimal("0.20"), "caller_rate", Decimal(20)),
        (Decimal(0), "caller_rate", Decimal(0)),
    ],
    ids=["computed", "explicit", "explicit_zero"],
)
def test_final_tax_decision_distinguishes_average_rate_from_caller_rate(
    caller_rate: Decimal | None, reason: str, tax: Decimal
) -> None:
    """On EUR 100 taxable, retain the supplied tax and how its rate was chosen."""
    inputs: dict[str, Decimal | str] = {"taxable": Decimal(100)}
    settlement = TfrSettlement(
        Decimal(100), None, tax=tax, caller_rate=caller_rate, inputs=inputs
    )

    decision = _tax_decision(settlement_context(), settlement)

    assert (decision.status, decision.reason_code, decision.amount) == (
        CalculationStatus.FINAL,
        reason,
        tax,
    )
    assert decision.inputs == inputs


def test_a_missing_opening_fund_is_an_incomplete_settlement_fact() -> None:
    """The issue keeps its capability, fact and incomplete status."""
    result = _issue(_FUND_UNKNOWN)

    assert (result.status, result.capability, result.fact, result.cause) == (
        CalculationStatus.INCOMPLETE,
        "termination_tfr",
        "tfr_fund",
        IssueCause.FACT,
    )


def test_no_provenance_has_no_location() -> None:
    """Absent provenance cannot identify a settlement source."""
    assert _location(None) is None
