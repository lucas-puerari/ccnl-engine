"""Signed ABI art. 108(8), PDF p. 256 and annex 3, PDF p. 298."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import ShiftWorkEvent
from italian_payroll_engine.working_time.inputs import ShiftKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


def test_a_tourist_branch_consultant_working_on_saturday() -> None:
    """One actual Saturday at a tourist branch adds EUR 18.42, not EUR 49.04.

    Annex 3 lists EUR 18.42 for Saturday consultancy in tourist branches;
    art. 108(8) excludes combining it with a shift allowance. The employer
    certifies the tourist-branch duty through the service code.
    """
    result = commercio_run(
        ShiftWorkEvent(
            date(2026, 3, 14),
            hours=Decimal(5),
            shifts=1,
            kind=ShiftKind.DAY,
            service="abi_tourist_saturday",
        ),
        ccnl_id="bancari-abi",
        level_code="3A1",
    )
    assert [
        item.amount for item in result.pay_items if item.item_id.endswith("_evt0")
    ] == [Decimal("18.42")]
