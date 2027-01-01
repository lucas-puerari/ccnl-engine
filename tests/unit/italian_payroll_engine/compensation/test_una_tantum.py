"""The una tantum of the agenti immobiliari FIAIP renewal of 19 May 2025.

Art. 163 (pp. 97-98, sha256
560d16410d3e41dc0bfb00bfe2a40ef65f2cd900234aeaee92018ed9fa21ead5): two
installments, from 1 September 2025 and 1 May 2026, level IV EUR 100.00
each; in full to a hire before 1 January 2024, "proporzionalmente ai mesi
lavorati tra la data di assunzione e il 1° maggio 2025" to a hire from 1
January 2024.  The covered period, January 2024 to April 2025, is 16
months: 12 of 2024 and 4 of 2025.

- May 2026, hired 2023: 100.00, all of earlier years, taxed apart.
- September 2025, hired 2023: 12/16 = 75.00 of 2024 apart, 25.00 of 2025
  with the run.
- Hired 1 October 2024: 7 of the 16 months, 43.75.
- Half time: 50.00.

The readings are sourced (art. 152 p. 93, art. 64 p. 61, art. 193 p. 107):
the run carries no engine limitation and its decision is final, or
incomplete without the employment period.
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
    PriorYearTaxFacts,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def test_september_2025_splits_2024_from_2025() -> None:
    """12 of the 16 covered months are of 2024 (the bundle has no 2025 tax)."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2025, month=9),
            employer=SimpleNamespace(subsector=None),
            una_tantum_advance=None,
            payment_date=date(2025, 9, 27),
            level_code="IV",
            employment_period=EmploymentPeriod(date(2023, 3, 1)),
            weekly_hours=None,
            full_time_weekly_hours=None,
            prior_year=PriorYearTaxFacts(),
        ),
    )
    events, met = una_tantum_events(
        request, load_ccnl("agenti-immobiliari-fiaip"), RunKind.REGULAR
    )
    assert met
    assert [(e.reference_period, e.amount, e.event_date) for e in events] == [
        (PeriodId(2024, 12), Decimal("75.00"), date(2025, 9, 1)),
        (PeriodId(2025, 4), Decimal("25.00"), date(2025, 9, 1)),
    ]
    assert una_tantum_events(
        request, load_ccnl("agenti-immobiliari-fiaip"), RunKind.THIRTEENTH
    ) == ((), ())
