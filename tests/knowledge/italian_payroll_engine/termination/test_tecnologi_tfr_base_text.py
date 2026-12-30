"""Sequence table A salary in university TFR and TFS at exit."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    PublicEndOfService,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("universita-tecnologi-aran")


@pytest.mark.parametrize(
    ("regime", "expected"),
    [
        (PublicEndOfService.TFR_EMPLOYER, "230.96"),
        (PublicEndOfService.TFR_INPS, "0"),
        (PublicEndOfService.TFS, "0"),
    ],
)
def test_only_one_end_of_service_accrual(
    regime: PublicEndOfService, expected: str
) -> None:
    """Sequence table A p. 9; 2026 B1 p. 21; art. 9(2) p. 10.

    March 2026 monthly salary is 2,878.15. One accrued thirteenth rateo
    is 2,878.15 / 12 = 239.85. Employer-held TFR accrual is therefore
    (2,878.15 + 239.85) / 13.5 = EUR 230.96. For TFR held at INPS and
    the distinct TFS regime no additional employer TFR payment is due.
    No Ateneo allowance or second termination cash accrual enters.
    """
    hired = date(2000, 1, 1) if regime is PublicEndOfService.TFS else date(2026, 3, 1)
    result = regular_period(
        year=2026,
        month=3,
        employment=Employment(
            ccnl_id="universita-tecnologi-aran",
            level_code="TECNOLOGO",
            contract_type=Permanent(),
            employment_period=EmploymentPeriod(
                hired, date(2026, 3, 31), TerminationCause.RESIGNATION
            ),
            pension_fund=NoPensionFund(),
            public_end_of_service=regime,
        ),
    )
    assert [i.amount for i in result.pay_items if i.kind == "base_salary_earning"] == [
        Decimal("2878.15")
    ]
    assert sum(
        (i.amount for i in result.pay_items if i.item_id.startswith("tfr_")),
        Decimal(0),
    ) == Decimal(expected)
