"""Signed 2023 replacement p. 6 sets a January wage basis for union dues.

Level 4 January 2026 pays 1418.88: one per cent rounds to EUR 14.19,
even after the April increase to EUR 1468.88. Fourteen contractual payments.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _run(start: date | None, run: PayrollRun | None = None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=run.month if run else 4),
            payment_date=date(2026, run.month if run else 4, 27),
            ccnl_id="vigilanza-privata-assiv",
            level_code="4",
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            union_dues_from=start,
            run=run,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _dues(result: PeriodResult) -> Decimal:
    return sum(
        (
            e.amount
            for e in result.ledger_entries
            if e.source_item_id.startswith("union_dues_")
        ),
        Decimal(0),
    )


@pytest.mark.parametrize("extra", [None, "thirteenth", "fourteenth"])
def test_delegated_dues_on_fourteen_payments(extra: str | None) -> None:
    """The January wage sets EUR 14.19 on each of fourteen payments."""
    run = (
        getattr(PayrollRun, extra)(
            year=2026, payment_month=6 if extra == "fourteenth" else 4
        )
        if extra
        else None
    )
    plain = _run(None, run)
    delegated = _run(date(2026, 1, 1), run)
    assert _dues(plain) == Decimal(0)
    assert _dues(delegated) == Decimal("14.19")
    assert delegated.period_gross == plain.period_gross
    assert delegated.period_net == plain.period_net - Decimal("14.19")


def test_a_future_delegation_has_no_dues() -> None:
    """Without an active request the worker keeps the full net pay."""
    assert _dues(_run(date(2026, 5, 1))) == Decimal(0)
