"""Direct checks of opening-fund and revaluation decision records."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.inputs import EmploymentPeriod, TfrFundBalance
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.loaders import load_tfr_revaluation_rules
from italian_payroll_engine.severance.revaluation.services import (
    run_tfr_revaluation,
    tfr_revaluation_decisions,
)
from italian_payroll_engine.types import present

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
    return cast(
        "RunContext",
        SimpleNamespace(
            run_kind=RunKind.REGULAR,
            request=SimpleNamespace(
                public_end_of_service=None,
                period_id=PeriodId(2026, 12),
                tfr_fund=fund,
                employment_period=EmploymentPeriod(date(hired, 1, 1)),
            ),
            contract=SimpleNamespace(year_rules=SimpleNamespace(tfr_revaluation=rules)),
        ),
    )


@pytest.mark.parametrize(
    ("hire", "fund", "reason", "missing"),
    [
        (2025, None, "required_fact_missing", True),
        (2026, None, "no_opening_fund", False),
        (2025, TfrFundBalance(2024, Decimal(500)), "fund_of_another_year", True),
        (2025, TfrFundBalance(2025, Decimal(0)), "no_opening_fund", False),
    ],
)
def test_revaluation_retains_december_moment_in_every_opening_fund_state(
    hire: int, fund: TfrFundBalance | None, reason: str, missing: bool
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


@pytest.mark.parametrize("identified", [False, True])
def test_revaluation_decision_uses_the_rate_ruleset_version(
    *, identified: bool
) -> None:
    """An identified rate carries its version even on a €0 opening fund."""
    rules = present(load_tfr_revaluation_rules(2026))
    identity = present(rules.ruleset).model_copy(
        update={"id": "tax/example", "version": "example-release"}
    )
    ctx = _context(
        2026,
        None,
        rules.model_copy(update={"ruleset": identity}) if identified else None,
    )

    (result,) = tfr_revaluation_decisions(ctx)

    expected = (
        ("tax/example:rate", "example-release")
        if identified
        else ("tax/2026/tfr-revaluation:rate", "2026")
    )
    assert (result.rule, result.rule_version, result.amount) == (*expected, Decimal(0))
