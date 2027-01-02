"""One posted entry is enough to check tax-code consistency."""

from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.remittance.validators import (
    check_remittance_code_consistent,
)
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    ResultBuilder,
    ledger_entry,
)


@pytest.mark.parametrize(
    ("account", "code", "words"),
    [
        (AccountKind.ORDINARY_TAX, None, "has no codice tributo"),
        (AccountKind.ORDINARY_TAX, "1002", "carries codice tributo 1002"),
        (AccountKind.ORDINARY_TAX, "1001", None),
        (AccountKind.CASH_EARNINGS, "1001", "carries codice tributo 1001"),
        (AccountKind.CASH_EARNINGS, None, None),
    ],
)
def test_only_the_accounts_that_admit_a_tax_code_may_carry_it(
    account: AccountKind, code: str | None, words: str | None
) -> None:
    """Ordinary IRPEF needs 1001; cash earnings must have no code."""
    entry = ledger_entry("line", account, Decimal(16)).model_copy(
        update={"remittance_code": code}
    )
    result = ResultBuilder(ledger_entries=(entry,)).build()
    expected = (
        []
        if words is None
        else [
            ReconciliationViolation(
                InvariantCode.REMITTANCE_CODE_CONSISTENT,
                f"LedgerEntry 'e_line' on {account.value} {words}",
            )
        ]
    )
    assert check_remittance_code_consistent(result) == expected
