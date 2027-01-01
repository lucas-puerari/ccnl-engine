"""Compensation and the single recovery threshold of somma esente."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.tax_credit.account.models import SommaEsenteAccount
from italian_payroll_engine.tax_credit.recovery.models import InstallmentRun
from italian_payroll_engine.tax_credit.somma_esente.settlement.services import (
    Settlement,
    settle,
)
from italian_payroll_engine.withholding.schedule.models import WithholdingPosition


@pytest.mark.parametrize(
    ("excess", "reason"),
    [
        ("60", "overpayment_recovered"),
        ("60.01", "overpayment_recovered_at_termination"),
    ],
)
def test_final_run_recovers_the_excess_with_compensation(
    excess: str, reason: str
) -> None:
    """The last run recovers the full excess and records €15 of compensation."""
    overpaid = Decimal(excess)
    settled = settle(
        Decimal(500),
        Decimal(0),
        WithholdingPosition(slots=12, remaining=1, upcoming=(), settles=True),
        SommaEsenteAccount(recognized=Decimal(500) + overpaid),
        None,
        InstallmentRun(final=True),
        deduction=Decimal(15),
    )
    assert settled == Settlement(-overpaid, reason, compensated=Decimal(15))
