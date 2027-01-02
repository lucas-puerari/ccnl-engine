"""Unit tests for attributing ledger entries to payroll decisions."""

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.reconciliation.attribution.validators import (
    ACCOUNT_CAPABILITIES,
    check_amount_has_decision,
    entry_capabilities,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    COMPETENCE,
    PAYMENT_DATE,
    ResultBuilder,
    ledger_entry,
)


def test_reports_only_nonzero_entries_without_a_matching_decision() -> None:
    """Neither a zero posting nor a decided account stops the scan."""
    postings = (
        ("zero", AccountKind.CASH_EARNINGS, "overtime_earning", Decimal(0)),
        ("accrual", AccountKind.TFR_ACCRUAL, "tfr_item", Decimal(10)),
        (
            "premium",
            AccountKind.CASH_EARNINGS,
            "night_holiday_shift_earning",
            Decimal(5),
        ),
        ("unmapped", AccountKind.CASH_EARNINGS, "unmapped_item", Decimal(-2)),
    )
    entries = tuple(
        LedgerEntry(
            entry_id=item_id,
            competence_period=COMPETENCE,
            payment_date=PAYMENT_DATE,
            pay_item_id=item_id,
            pay_item_kind=kind,
            account=account,
            amount=amount,
        )
        for item_id, account, kind, amount in postings
    )
    tfr_decision = CalculationDecision(
        capability="tfr",
        status=CalculationStatus.FINAL,
        reason_code="decided",
        rule="tfr",
        rule_version="1",
        amount=Decimal(10),
    )
    result = replace(
        ResultBuilder(ledger_entries=entries).build(), decisions=(tfr_decision,)
    )

    assert check_amount_has_decision(result) == [
        ReconciliationViolation(
            invariant_id=InvariantCode.AMOUNT_HAS_DECISION,
            message=(
                "entry premium (cash_earnings, night_holiday_shift_earning) "
                "has no decision of holiday_work, night_work, shift_work"
            ),
            actual=Decimal(5),
        ),
        ReconciliationViolation(
            invariant_id=InvariantCode.AMOUNT_HAS_DECISION,
            message=(
                "entry unmapped (cash_earnings, unmapped_item) "
                "has no decision of no mapped capability"
            ),
            actual=Decimal(-2),
        ),
    ]


def test_the_award_of_a_bilateral_fund_is_posted_by_the_bonus() -> None:
    """Its own pay-item kind keeps the capability of a bonus."""
    entry = ledger_entry("award", AccountKind.CASH_EARNINGS, Decimal(100))
    award = entry.model_copy(
        update={"pay_item_kind": "bilateral_income_support_earning"}
    )
    assert entry_capabilities(award) == {"bonus"}


def test_an_account_without_a_capability_maps_to_none_of_them(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An account nobody mapped gives an empty set, not a missing value."""
    entry = ledger_entry("tfr", AccountKind.TFR_ACCRUAL, Decimal(10))
    assert entry_capabilities(entry) == {"tfr"}
    monkeypatch.delitem(ACCOUNT_CAPABILITIES, AccountKind.TFR_ACCRUAL)
    assert entry_capabilities(entry) == frozenset()
