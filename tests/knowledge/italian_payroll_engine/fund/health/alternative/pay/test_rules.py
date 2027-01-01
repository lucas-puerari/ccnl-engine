"""The element of an omitted fund among the allowances of the level.

The hand figures of the whole runs are those of the text test of the clauses.
"""

from __future__ import annotations

import pytest

from tests.knowledge.italian_payroll_engine.fund import (
    test_commercio_omitted_fund_text as text,
)

pytestmark = pytest.mark.census("commercio-confcommercio")


def test_the_whole_runs() -> None:
    """The month, the end of the employment and the quotas."""
    text.test_the_element_is_paid_as_pay_of_the_month("fondo_est", "4", 20, "8.00")
    text.test_the_end_of_the_employment_holds_it()
    text.test_the_quotas_of_the_month_hold_it(
        text._MARCH, text._OVERTIME, "_evt0", "0.95"
    )
