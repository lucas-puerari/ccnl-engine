"""2024 art. 83(1)-(4), PDF p. 101: monthly union delegation.

Sequence art. 2 PDF p. 4 limits pay to the sequence. From March 2026,
Table B2 PDF p. 22 sets EUR 2,878.15 in the entry band; a EUR 19.82
union-set monthly quota does not change gross but lowers regular net
by EUR 19.82. The amount is supplied by the caller, not the agreement.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("universita-tecnologi-aran")


def test_delegated_dues_from_regular_net() -> None:
    """The union sets the rate, the caller reports the effective delegation."""

    def run(delegated: bool) -> PeriodResult:
        return calculate_period(
            PeriodCalculationRequest(
                employer=EmployerProfile(headcount=Headcount(20)),
                period_id=PeriodId(2026, 3),
                payment_date=date(2026, 3, 27),
                ccnl_id="universita-tecnologi-aran",
                level_code="TECNOLOGO",
                union_dues_from=date(2026, 2, 1) if delegated else None,
                union_dues_amount=Decimal("19.82") if delegated else None,
            ),
            repo=bundled_repository(),
            resolver=bundled_policies(),
        )

    plain, signed = run(False), run(True)
    assert signed.period_gross == plain.period_gross == Decimal("2878.15")
    assert signed.period_net == plain.period_net - Decimal("19.82")
