"""Renewal 30 May 2023 p. 22: end during probation, no notice, ratei due."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    terminate,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_a_guard_leaving_during_probation_keeps_the_accrued_month() -> None:
    """Hired 1 March, leaves 20 March: one month over 15 days, 1,418.88 / 12."""
    result = terminate(
        Leaver(
            "vigilanza-privata-assiv", "4", date(2026, 3, 1), WorkerCategory.OPERAIO
        ),
        date(2026, 3, 20),
        probation_until=date(2026, 4, 30),
    )
    assert amounts(result, "extra_month_thirteenth") == [Decimal("118.24")]
    assert amounts(result, "extra_month_fourteenth") == [Decimal("118.24")]
    assert [i for i in result.pay_items if i.kind == "notice_indemnity_item"] == []
