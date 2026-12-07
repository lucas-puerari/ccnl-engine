"""Chimica: the Fibre sector on its July 2024 table.

Intesa of 8/1/2024 (CNEL n. 178786, p. 3), Settore Fibre, column "Dal 1°
luglio 2024": D1 minimo 1871.03 and IPO 314.23, 2185.26; the 2025 renewal
defers the sector tables ("saranno diffusi non appena definiti"), so the
row stays in force.  An employer stating no sub-sector is of the general
chemical table: D1 2420.26 from 1 July 2026.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from ccnl_engine.balance.models import PeriodState
from ccnl_engine.employer.inputs import EmployerProfile, Headcount
from ccnl_engine.period.requests import PeriodCalculationRequest
from ccnl_engine.period.results import PeriodResult
from ccnl_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from ccnl_engine.run.types import PeriodId


def _run(subsector: str | None) -> PeriodResult:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(
                headcount=Headcount(50),
                second_level_premium=True,
                subsector=subsector,
            ),
            period_id=PeriodId(year=2026, month=9),
            payment_date=date(2026, 9, 27),
            ccnl_id="chimica-farmaceutica-federchimica",
            level_code="D1",
            opening_state=PeriodState.zero(),
            roles=frozenset(),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def test_the_fibre_row_of_july_2024() -> None:
    """September 2026, Fibre D1: 1871.03 + 314.23 = 2185.26."""
    assert _run("fibre").period_gross == Decimal("2185.26")


def test_no_sub_sector_is_the_general_table() -> None:
    """Unstated, the chemical table and no sub-sector issue."""
    result = _run(None)
    assert result.period_gross == Decimal("2420.26")
    assert not any("subsector" in issue.code for issue in result.issues)
