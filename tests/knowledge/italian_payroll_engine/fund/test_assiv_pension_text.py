"""Renewal 30 May 2023, pension article, signed PDF p. 29.

Level 4 April 2026 TFR base EUR 1,468.88: half a percent is EUR 7.34
from each side. The first enrolment adds EUR 11.88 and EUR 3.62.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    PensionFundEnrolment,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _contributions(
    enrolled_on: date | None, code: str = "FONTE"
) -> tuple[Decimal, Decimal]:
    """Return the pension contribution accounts of an April GPG payslip.

    Returns:
        Employer and employee sums, respectively.
    """
    result = commercio_run(
        month=4,
        ccnl_id="vigilanza-privata-assiv",
        level_code="4",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        employer=EmployerProfile(headcount=Headcount(10)),
        pension_fund=(
            PensionFundEnrolment(
                code, Decimal("0.005"), tfr_to_fund=True, enrolled_on=enrolled_on
            )
            if enrolled_on is not None
            else None
        ),
    )
    return tuple(
        sum(
            (e.amount for e in result.ledger_entries if e.account == account),
            Decimal(0),
        )
        for account in ("pension_fund_employer", "pension_fund_employee")
    )  # type: ignore[return-value]


@pytest.mark.parametrize("code", ["FONTE", "PREVIDENZA_COOPERATIVA"])
def test_enrolled_worker_pays_both_shares_and_joining_fee(code: str) -> None:
    """0.5% x 1,468.88 = 7.34 each; initial shares 11.88 and 3.62."""
    assert _contributions(date(2026, 1, 1), code) == (
        Decimal("7.34"),
        Decimal("7.34"),
    )
    assert _contributions(date(2026, 4, 1), code) == (
        Decimal("19.22"),
        Decimal("10.96"),
    )


def test_no_election_does_not_infer_a_worker_contribution() -> None:
    """Voluntary enrolment: no 0.5% worker contribution before joining."""
    assert _contributions(None) == (Decimal(0), Decimal(0))
