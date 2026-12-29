"""ABI art. 35(30-31), signed PDF p. 78: normal pay for scheduled retraining."""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import PayrollRun
from tests.knowledge.italian_payroll_engine.compensation.test_abi_tables_and_hours_text import (  # noqa: E501
    _run,
)

pytestmark = pytest.mark.census("bancari-abi")


def test_a_month_with_in_shift_retraining_still_pays_the_whole_wage() -> None:
    """The FOC's EUR 90 per person-day is paid to the firm, not the worker.

    Art. 35(30), p. 78: the employee's regular scheduled training receives
    normal remuneration. For 3A1 in March 2026 this is EUR 2,742.34, not
    EUR 2,832.34; training within the shift is not an extra-hours event.
    """
    result = _run("3A1", PayrollRun.regular(2026, 3))
    assert result.period_gross == Decimal("2742.34")
    assert all("training" not in item.item_id for item in result.pay_items)
