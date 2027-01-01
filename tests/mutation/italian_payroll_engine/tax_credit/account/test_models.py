"""The reason code of a credit account."""

from __future__ import annotations

import pytest

from italian_payroll_engine.tax_credit.account.models import TrattamentoAccount


def test_a_reason_that_is_not_a_code_is_refused() -> None:
    """Lower snake case, as the decisions write it."""
    with pytest.raises(ValueError, match="snake") as refused:
        TrattamentoAccount(reason="Income above")

    assert str(refused.value) == (
        "TrattamentoAccount.reason must be lower snake case; got 'Income above'"
    )
