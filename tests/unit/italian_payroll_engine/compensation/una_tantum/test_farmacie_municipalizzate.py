"""The una tantum 2027 of the Farmacie municipalizzate (accordo 22/10/2026).

Art. 60 (pp. 17-18, sha256
f2d483ad43109956a4cc7e51bda2dfe5883da8e4cf43222464fb433e3f200c87): 250.00
at level 1 in January 2027, pro quota of the 21 months from 1 January 2025
to 30 September 2026 "con esclusione dei soli periodi di aspettativa non
retribuita", proportional for the part time: the caller states the
full-time months lost.  Three months lost: 250 x 18 / 21 = 214.29.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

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

_FARMACIE = load_ccnl("farmacie-municipalizzate-assofarm")


def _paid(reduced: Decimal | None, hours: int = 38) -> Decimal | None:
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2027, month=1),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2027, 1, 27),
            level_code="1",
            employment_period=EmploymentPeriod(date(2020, 1, 1)),
            weekly_hours=WeeklyHours(Decimal(hours)),
            full_time_weekly_hours=WeeklyHours(Decimal(38)),
            contract_type=Permanent(),
            prior_year=PriorYearTaxFacts(),
            una_tantum_reduced_months=reduced,
        ),
    )
    events, _ = una_tantum_events(request, _FARMACIE, RunKind.REGULAR)
    if not events:
        return None
    return sum((e.amount for e in events), Decimal(0))


def test_the_months_lost_come_off_the_twenty_one() -> None:
    """Whole period 250.00; three months of aspettativa lost 214.29."""
    assert _paid(Decimal(0)) == Decimal("250.00")
    assert _paid(Decimal(3)) == Decimal("214.29")


def test_the_part_time_is_in_the_months_stated_not_in_the_run() -> None:
    """Half time in the run, no month stated lost: the whole 250.00."""
    assert _paid(Decimal(0), hours=19) == Decimal("250.00")


def test_unknown_months_lost_pay_nothing() -> None:
    """Without the months lost the run pays no una tantum."""
    assert _paid(None) is None
