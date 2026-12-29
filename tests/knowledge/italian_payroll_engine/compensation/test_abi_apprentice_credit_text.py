"""ABI art. 36(5), signed PDF p. 86: half apprentice service for steps."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment, PayrollRun, PeriodInput
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

pytestmark = pytest.mark.census("bancari-abi")


def _pay(apprenticeship_months: int) -> Decimal:
    worker = Employment(
        ccnl_id="bancari-abi",
        level_code="3A1",
        contract_type=Permanent(),
        seniority=SeniorityFact(
            30,
            date(2026, 3, 1),
            SenioritySource.EMPLOYER_RECORDS,
            apprenticeship_months=apprenticeship_months,
        ),
        pension_fund=NoPensionFund(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
    )
    return ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 3),
            payment_date=date(2026, 3, 20),
            employment=worker,
            employer=EMPLOYER,
            opening_state=fresh_tax_year(2026),
        )
    ).period_gross


def test_half_of_a_completed_apprenticeship_counts_towards_the_first_step() -> None:
    """30 regular + half of 36 apprentice months = 48: first step EUR 49.54.

    Without the apprentice service, 30 months is short of the 48-month first
    step. The signed 3A1 March 2026 table pays EUR 2,742.34 without steps.
    """
    assert _pay(0) == Decimal("2742.34")
    assert _pay(36) == Decimal("2791.88")
