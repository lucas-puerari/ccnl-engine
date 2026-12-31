"""Forestry clerks: coordinated 2025-2028 CCNL, Art. 27, pp. 60-61."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("sistemazioni-idraulico-forestali-impiegati")


def test_fifth_level_dismissal_indemnity() -> None:
    """Price 183 of 184 calendar days at six months of 1759.46 plus ratei."""
    result = terminate(
        Leaver(
            "sistemazioni-idraulico-forestali-impiegati",
            "I5",
            date(2025, 6, 1),
            WorkerCategory.IMPIEGATO,
        ),
        date(2026, 3, 1),
    )
    notice = decision(result, "notice_indemnity_due")
    assert notice.inputs["notice_first_day"] == "2026-03-01"
    assert notice.inputs["notice_last_day"] == "2026-08-31"
    assert notice.amount == Decimal("12249.28")
