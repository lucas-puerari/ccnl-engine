"""A non-zero entry whose capabilities took no decision is a violation."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.attribution.validators import (
    check_amount_has_decision,
)
from italian_payroll_engine.reconciliation.types import InvariantCode
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


@pytest.fixture(scope="module")
def run() -> PeriodResult:
    """Return a plain monthly run, to be given other entries and no decision.

    Returns:
        The result of March 2026.
    """
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _entry(run: PeriodResult, account: AccountKind, kind: str) -> LedgerEntry:
    return run.ledger_entries[0].model_copy(
        update={
            "entry_id": "e-1",
            "account": account,
            "pay_item_kind": kind,
            "amount": Decimal("12.50"),
        }
    )


@pytest.mark.parametrize(
    ("account", "kind", "expected"),
    [
        (
            AccountKind.CASH_EARNINGS,
            "night_holiday_shift_earning",
            "holiday_work, night_work, shift_work",
        ),
        (AccountKind.CASH_EARNINGS, "unheard_of_item", "no mapped capability"),
    ],
)
def test_the_violation_names_the_entry_and_who_could_decide_it(
    run: PeriodResult, account: AccountKind, kind: str, expected: str
) -> None:
    """One violation, with the amount and the capabilities in name order."""
    result = replace(run, ledger_entries=(_entry(run, account, kind),), decisions=())

    [violation] = check_amount_has_decision(result)

    assert violation.invariant_id is InvariantCode.AMOUNT_HAS_DECISION
    assert violation.actual == Decimal("12.50")
    assert violation.message == (
        f"entry e-1 ({account.value}, {kind}) has no decision of {expected}"
    )
