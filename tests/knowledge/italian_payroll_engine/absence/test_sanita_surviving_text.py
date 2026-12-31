"""Pay clauses carried forward from the signed Sanità CCNL of 21 May 2018."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


pytestmark = pytest.mark.census("sanita-aran")


def _run(
    *events: ArrearsEvent,
    roles: frozenset[str] = frozenset(),
) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id="sanita-aran",
        level_code="PROFESSIONISTI",
        category=WorkerCategory.IMPIEGATO,
        roles=roles,
    )


@pytest.mark.parametrize(
    ("role", "amount"),
    [("legacy_coordination", "129.11"), ("legacy_nursing_single_shift", "25.82")],
    ids=["coordination", "single-shift"],
)
def test_legacy_allowance_and_absorption(role: str, amount: str) -> None:
    """Art. 23 c. 5 p. 34: EUR 1,678.48/13 or 309.84/12 before absorption."""
    basic = _run(roles=frozenset({role}))
    assert gross_before_public_tfr(basic) == Decimal("2174.27") + Decimal(amount)
    medium = _run(roles=frozenset({role, "incarico_medio"}))
    assert gross_before_public_tfr(medium) == Decimal("2405.04")


def test_criminal_clearance_posts_declared_arrears() -> None:
    """Art. 68 c. 8 PDF p. 81: EUR 900 due less EUR 400 paid leaves EUR 500."""
    result = _run(
        ArrearsEvent(
            date(2026, 3, 10), Decimal(500), reference_period=PeriodId(2026, 2)
        )
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ] == [Decimal(500)]
