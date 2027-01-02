"""Direct checks of opening-fund and revaluation decision records."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import EmploymentPeriod, TfrFundBalance
from italian_payroll_engine.severance.loaders import load_tfr_revaluation_rules
from italian_payroll_engine.severance.revaluation.services import (
    run_tfr_revaluation,
    tfr_revaluation_decisions,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.revaluation.models import TfrRevaluationRules


def _context(
    hired: int, fund: TfrFundBalance | None, rules: TfrRevaluationRules | None = None
) -> RunContext:
    """Build the inputs the December run reads from its context.

    Returns:
        A December run with the specified opening-fund facts.
    """
    ctx = settlement_context(
        month=12, period=EmploymentPeriod(date(hired, 1, 1)), tfr_fund=fund
    )
    year_rules = ctx.contract.year_rules.model_copy(update={"tfr_revaluation": rules})
    return replace(ctx, contract=replace(ctx.contract, year_rules=year_rules))


@pytest.mark.parametrize(
    ("hire", "fund", "reason", "missing", "inputs"),
    [
        (2025, None, "required_fact_missing", True, {"fund": "unknown"}),
        (2026, None, "no_opening_fund", False, {"fund": Decimal("0.00")}),
        (
            2025,
            TfrFundBalance(2024, Decimal(500)),
            "fund_of_another_year",
            True,
            {"fund": "unknown", "fund_year": "2024"},
        ),
        (
            2025,
            TfrFundBalance(2025, Decimal(0)),
            "no_opening_fund",
            False,
            {"fund": Decimal(0)},
        ),
    ],
)
def test_revaluation_retains_december_moment_in_every_opening_fund_state(
    hire: int,
    fund: TfrFundBalance | None,
    reason: str,
    missing: bool,
    inputs: dict[str, Decimal | str],
) -> None:
    """New hires and known empty funds revalue by zero, not unknown amounts."""
    result = present(run_tfr_revaluation(_context(hire, fund)))

    assert (result.moment, result.reason, result.missing_fund) == (
        "year_end",
        reason,
        missing,
    )
    assert result.amount == (None if missing else Decimal(0))
    assert result.status == (
        CalculationStatus.INCOMPLETE if missing else CalculationStatus.FINAL
    )
    assert result.inputs == {"moment": "year_end", **inputs}


@pytest.mark.parametrize(
    ("loaded", "identified"),
    [(False, False), (True, True), (True, False)],
    ids=["no_rules", "identified_rules", "rules_without_identity"],
)
def test_revaluation_decision_uses_the_rate_ruleset_version(
    *, loaded: bool, identified: bool
) -> None:
    """An identified rate carries its version even on a €0 opening fund."""
    rules = present(load_tfr_revaluation_rules(2026))
    identity = present(rules.ruleset).model_copy(
        update={"id": "tax/example", "version": "example-release"}
    )
    ctx = _context(
        2026,
        None,
        rules.model_copy(update={"ruleset": identity if identified else None})
        if loaded
        else None,
    )

    (result,) = tfr_revaluation_decisions(ctx)

    expected = (
        ("tax/example:rate", "example-release")
        if identified
        else ("tax/2026/tfr-revaluation:rate", "2026")
    )
    assert (result.rule, result.rule_version, result.amount) == (*expected, Decimal(0))
    assert result.source == (
        present(rules.rate.provenance).location if loaded else None
    )
    assert result.capability == "tfr_revaluation"
    assert result.status == CalculationStatus.FINAL
    assert result.inputs == {"moment": "year_end", "fund": Decimal("0.00")}
