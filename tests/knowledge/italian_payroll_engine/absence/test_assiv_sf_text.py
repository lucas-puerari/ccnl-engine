"""ASSIV security services: injury, union dues, sickness and the daily pay.

2013 art. 127 and the 2023 shared dues clause.  Art. 124 (PDF p. 83), reached
through art. 30 of the section (p. 119) and art. 125: "la normale retribuzione
netta mensile [...] per un periodo massimo di 180 giorni".  Art. 10 of the
section (p. 111): the daily pay is over 22 or 26.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import (
    AbsenceEvent,
    InpsSicknessBase,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod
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


@pytest.mark.parametrize("last_day", [29, 31], ids=["day-180", "day-182"])
def test_sickness_pays_180_days(last_day: int) -> None:
    """Sick from 1 October 2025, so 29 March 2026 is the 180th day.

    1262.86 x 24 / 26 = 1165.72 for the days to the 29th, nothing after.
    """
    episode = SicknessEpisode(
        "s",
        date(2025, 10, 1),
        date(2026, 3, last_day),
        inps_recognized=True,
        inps_base=InpsSicknessBase(Decimal("1262.86"), Decimal(0), paid_days=26),
    )
    result = commercio_run(
        episode,
        ccnl_id=_AGREEMENT,
        level_code="D",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
    )
    (decision,) = [d for d in result.decisions if d.capability == "sickness"]

    assert decision.inputs["employer_integration"] == Decimal("1165.72")


@pytest.mark.parametrize(
    ("week", "quota"),
    # 1262.86 / 22 and / 26
    [(5, "-57.40"), (6, "-48.57")],
    ids=["five-days", "six-days"],
)
def test_the_daily_pay_of_the_week(week: int, quota: str) -> None:
    """An unpaid day takes off one daily pay."""
    result = commercio_run(
        AbsenceEvent(date(2026, 3, 4), Decimal(8), working_days=1),
        ccnl_id=_AGREEMENT,
        level_code="D",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        full_time_week_days=week,
    )
    (decision,) = [d for d in result.decisions if d.capability == "absence"]

    assert decision.amount == Decimal(quota)
