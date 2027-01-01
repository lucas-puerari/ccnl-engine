"""Invariant of attribution: every posted amount rests on a decision."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.cash.account.models import WithholdingShortfall
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.event.facade import OvertimeEvent, WelfareEvent
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.reconciliation.attribution.validators import (
    ACCOUNT_CAPABILITIES,
    KIND_ACCOUNTS,
    check_amount_has_decision,
)
from italian_payroll_engine.reconciliation.types import InvariantCode
from italian_payroll_engine.reconciliation.validators import reconcile
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_INVARIANT = "amount_has_decision"
_DAY = date(2026, 3, 10)


def _result() -> PeriodResult:
    return calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            opening_state=PeriodState.zero(),
            events=(
                OvertimeEvent(_DAY, Decimal(4), Decimal("15.00")),
                WelfareEvent(_DAY, Decimal(100)),
            ),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )


def _without(result: PeriodResult, capability: str) -> PeriodResult:
    return replace(
        result,
        decisions=tuple(d for d in result.decisions if d.capability != capability),
    )


def test_engine_run_holds() -> None:
    """Salary, contributions, TFR, IRPEF and the events all have decisions."""
    assert check_amount_has_decision(_result()) == []


def test_carried_surtax_rests_on_the_cap_decision() -> None:
    """Surtax carried from an earlier run is withheld without a residence.

    The run declares no region or municipality, so no surtax decision is
    taken; the 40.00 carried in is withheld and decided by the cap.
    """
    opening = PeriodState.zero()
    carried = WithholdingShortfall(surtax=Decimal("40.00"))
    opening = replace(opening, cash=replace(opening.cash, shortfall=carried))
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="metalmeccanico-federmeccanica",
            level_code="C3",
            opening_state=opening,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    surtax = [
        e.amount for e in result.ledger_entries if e.account is AccountKind.SURTAX
    ]
    assert surtax == [Decimal("40.00")]
    reasons = {d.reason_code for d in result.decisions}
    assert "shortfall_withheld" in reasons
    assert check_amount_has_decision(result) == []


def test_entry_without_its_decision_is_reported() -> None:
    """Dropping the overtime decision leaves its earning unattributed."""
    (violation,) = check_amount_has_decision(_without(_result(), "overtime"))
    assert violation.invariant_id == _INVARIANT
    assert "overtime_earning" in violation.message
    assert "has no decision of overtime" in violation.message
    # 15.00 EUR x (2 h x 1.25 + 2 h x 1.30), the daily tiers of the CCNL.
    assert violation.actual == Decimal("76.50")


def test_account_entries_map_by_account() -> None:
    """Without the TFR decision the TFR accrual entry is reported."""
    violations = check_amount_has_decision(_without(_result(), "tfr"))
    assert [v.message.split(" ")[1] for v in violations] == ["tfr_2026-03-regular"]


def test_unmapped_kind_is_reported() -> None:
    """An earnings kind no capability posts cannot be attributed."""
    result = _result()
    entries = tuple(
        e.model_copy(update={"pay_item_kind": "unmapped_item"})
        if e.pay_item_kind == "welfare_item"
        else e
        for e in result.ledger_entries
    )
    (violation,) = check_amount_has_decision(replace(result, ledger_entries=entries))
    assert "no decision of no mapped capability" in violation.message


def test_zero_amounts_need_no_decision() -> None:
    """A zero entry posts nothing, so it needs no decision."""
    result = _without(_result(), "tfr")
    entries = tuple(
        e.model_copy(update={"amount": Decimal(0)})
        if e.account is AccountKind.TFR_ACCRUAL
        else e
        for e in result.ledger_entries
    )
    assert check_amount_has_decision(replace(result, ledger_entries=entries)) == []


def test_every_account_is_mapped() -> None:
    """Each account maps by kind or by account, never by both or neither."""
    assert set(AccountKind) == KIND_ACCOUNTS | set(ACCOUNT_CAPABILITIES)
    assert not KIND_ACCOUNTS & set(ACCOUNT_CAPABILITIES)


def test_reconcile_reports_the_invariant() -> None:
    """The invariant runs with the others."""
    result = _without(_result(), "irpef")
    codes = {v.invariant_id for v in reconcile(result, PeriodState.zero()).violations}
    assert _INVARIANT in codes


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
