"""SMI art. 54, signed 2022 PDF p. 73: damages from net pay.

The firm contests EUR 600 of damage. The caller attests an EUR 80 monthly
instalment below the 10% net cap; at termination all EUR 600 is due.
The contract caps instalments at 10% of each period's net pay, not gross.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PersonalWithholding,
    PersonalWithholdingKind,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


@pytest.mark.parametrize(
    ("ended", "expected"),
    [(None, "80.00"), (date(2026, 3, 31), "600.00")],
    ids=["monthly", "at-end"],
)
def test_damages_are_withheld_from_net(ended: date | None, expected: str) -> None:
    """The signed 10% net cap is an attested caller fact, not gross pay."""
    day = date(2026, 3, 1)
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        roles=frozenset(),
        seniority=new_hire(2026),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        employment_period=EmploymentPeriod(
            date(2026, 1, 1),
            ended,
            TerminationCause.RESIGNATION if ended else None,
            just_cause=False if ended else None,
        ),
        personal_withholdings=(
            PersonalWithholding(
                "damage",
                PersonalWithholdingKind.EMPLOYER_ADVANCE,
                day,
                day,
                Decimal(600),
                Decimal(80),
                whole_at_end=True,
            ),
        ),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        decision.amount
        for decision in result.decisions
        if decision.inputs.get("withholding_id") == "damage"
    ] == [Decimal(expected)]
