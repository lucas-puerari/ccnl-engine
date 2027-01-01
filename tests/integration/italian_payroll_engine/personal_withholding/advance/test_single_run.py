"""An advance settled by a run calculated alone.

The last run of the employment is the run of the month it ends in, also for a
caller whose opening state does not hold the runs before it.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import PersonalWithholding, PersonalWithholdingKind
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_CODE = "employer_advance_residual"


@pytest.mark.parametrize(
    ("whole", "ended", "taken", "asked"),
    [
        (True, True, "231.72", False),
        (None, True, "100", True),
        (False, True, "100", True),
        (True, False, "100", False),
    ],
)
def test_the_run_of_the_last_month_settles_the_advance(
    whole: bool | None, ended: bool, taken: str, asked: bool
) -> None:
    """The whole rest when stated; the instalment and a notice otherwise."""
    advance = PersonalWithholding(
        "inail",
        PersonalWithholdingKind.EMPLOYER_ADVANCE,
        date(2026, 3, 1),
        date(2026, 3, 1),
        Decimal("231.72"),
        Decimal(100),
        whole_at_end=whole,
    )
    result = run(
        "regular",
        4,
        ended=date(2026, 4, 30) if ended else None,
        employment={"personal_withholdings": (advance,)},
    )
    (amount,) = [
        d.amount for d in result.decisions if d.inputs.get("withholding_id") == "inail"
    ]
    assert amount == Decimal(taken)
    assert (_CODE in {i.code for i in result.issues}) == asked
