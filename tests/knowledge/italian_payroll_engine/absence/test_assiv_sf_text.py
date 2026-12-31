"""ASSIV security services, 2013 art. 127 and the 2023 shared dues clause."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import WorkInjuryEvent
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_AGREEMENT = "vigilanza-privata-assiv-sf"
pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")


def _dues(result: PeriodResult) -> list[Decimal]:
    """Find the withholdings on the signed delegation.

    Returns:
        The amounts posted to the ledger for union dues.
    """
    return [
        e.amount
        for e in result.ledger_entries
        if e.source_item_id.startswith("union_dues_")
    ]


@pytest.mark.parametrize(
    ("week", "waiting", "top_up"),
    [(5, "176.30", "20.12"), (6, "149.17", "11.10")],
    ids=["five-days", "six-days"],
)
def test_injury_waiting_and_advance(week: int, waiting: str, top_up: str) -> None:
    """Full waiting at (1262.86 + 30)/22 or /26, times three days."""
    result = commercio_run(
        WorkInjuryEvent(date(2026, 3, 9), date(2026, 3, 13)),
        ccnl_id=_AGREEMENT,
        level_code="D",
        full_time_week_days=week,
    )
    (decision,) = [d for d in result.decisions if d.capability == "workplace_injury"]
    # INAIL: 1292.86/173 x 40/6 x 14/12 x 60% = 34.87. Its gross equivalent
    # is about 38.64; subtract from the gross day of 58.77 or 49.73.
    assert decision.inputs["carenza"] == Decimal(waiting)
    assert decision.inputs["indemnity"] == Decimal("34.87")
    assert decision.inputs["indemnity_advanced"] == "yes"
    assert decision.inputs["integration"] == Decimal(top_up)


@pytest.mark.parametrize(
    "run",
    [
        PayrollRun.regular(year=2026, month=7),
        PayrollRun.thirteenth(year=2026, payment_month=12),
        PayrollRun.fourteenth(year=2026, payment_month=6),
    ],
    ids=["monthly", "thirteenth", "fourteenth"],
)
def test_signed_delegation_uses_january_floor(run: PayrollRun) -> None:
    """1262.86 x 1% = 12.63, not 12.81 after the later wage increase."""
    plain = commercio_run(ccnl_id=_AGREEMENT, level_code="D", month=run.month, run=run)
    signed = commercio_run(
        ccnl_id=_AGREEMENT,
        level_code="D",
        month=run.month,
        run=run,
        union_dues_from=date(2026, 1, 1),
    )
    assert _dues(plain) == []
    assert _dues(signed) == [Decimal("12.63")]
    assert signed.period_gross == plain.period_gross
    assert signed.period_net == plain.period_net - Decimal("12.63")
