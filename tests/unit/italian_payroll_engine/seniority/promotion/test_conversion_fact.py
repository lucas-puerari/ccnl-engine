"""A nomination needs a stated conversion only when it can discard steps."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.seniority.promotion.policies import converted_award_missing

_NOMINATION = date(2026, 2, 1)


@pytest.mark.parametrize(
    ("convert", "level", "known_hire", "months", "stated", "missing"),
    [
        (True, "QD3", True, 48, False, True),
        (True, "QD3", True, 47, False, False),
        (True, "QD3", True, 48, True, False),
        (True, "QD3", False, 48, False, False),
        (True, "QD1", True, 48, False, False),
        (False, "QD3", True, 48, False, False),
    ],
)
def test_converted_award_requirement(
    convert: bool,
    level: str,
    known_hire: bool,
    months: int,
    stated: bool,
    *,
    missing: bool,
) -> None:
    """The restart and conversion must both apply; declared zero is a fact."""
    rules = load_ccnl("bancari-abi").parameters.seniority_increments.model_copy(
        update={"convert_steps_on_restart": convert}
    )
    fact = SeniorityFact(
        months,
        _NOMINATION,
        SenioritySource.PAYSLIP,
        earned=EarnedIncrements(0, Decimal(0)) if stated else None,
        promotion=SeniorityPromotion(_NOMINATION, "QD2"),
    )
    assert (
        converted_award_missing(
            rules,
            level,
            fact,
            date(2020, 1, 1) if known_hire else None,
            date(2026, 4, 1),
        )
        is missing
    )
    assert not converted_award_missing(rules, level, None, None, _NOMINATION)
