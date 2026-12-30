"""One-off, signed 2023 p. 43 and 2 December 2024 p. 1.

The September 2025 third tranche is EUR 130 at level 4, EUR 250.71 at
quadro, and EUR 65 for a 20/40-hour level-4 worker. Eligible on 30 May 2023
and still in service when the tranche falls due. It does not enter TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.una_tantum.rules import una_tantum_events
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    PriorYearTaxFacts,
    WeeklyHours,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def _paid(
    hired: date, *, level: str = "4", weekly: int = 40, month: int = 9
) -> Decimal:
    """Return the third tranche independently of other pay.

    Returns:
        The signed tranche due in the requested month, or zero.
    """
    request = SimpleNamespace(
        period_id=PeriodId(year=2025, month=month),
        payment_date=date(2025, month, 27),
        level_code=level,
        employment_period=EmploymentPeriod(hired),
        weekly_hours=WeeklyHours(Decimal(weekly)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
        contract_type=Permanent(),
        category=None,
        prior_year=PriorYearTaxFacts(),
        una_tantum_reduced_months=Decimal(0),
        employer=SimpleNamespace(subsector=None),
        una_tantum_advance=None,
    )
    events, _ = una_tantum_events(
        cast("PeriodCalculationRequest", request),
        load_ccnl("vigilanza-privata-assiv"),
        RunKind.REGULAR,
    )
    return sum((event.amount for event in events), Decimal(0))


@pytest.mark.parametrize(("level", "expected"), [("4", "130"), ("Q", "250.71")])
def test_eligible_worker_receives_the_third_tranche(level: str, expected: str) -> None:
    """The signed 2023 level table supplies September 2025 amounts."""
    assert _paid(date(2023, 5, 1), level=level) == Decimal(expected)


def test_part_timer_and_later_hire() -> None:
    """Half of EUR 130 is EUR 65; a later hire is not paid by the rule.

    One who came from another firm of the sector is due it: the caller states it.
    """
    assert _paid(date(2023, 5, 1), weekly=20) == Decimal(65)
    assert _paid(date(2023, 5, 31)) == Decimal(0)
    assert _paid(date(2023, 5, 1), month=8) == Decimal(0)
