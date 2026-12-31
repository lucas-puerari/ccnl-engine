"""Cemento, calce e gesso: ferie (art. 46) and sickness (art. 55), pp. 136, 149-150.

Art. 46: "per anzianità fino a 15 anni: 4 settimane; per anzianità oltre i
15 anni: 4 settimane e 2 giorni", five days a week: 20 days, then 22.

Art. 55: the job is kept "14 mesi di calendario [...] nell'ambito dei 30
mesi"; the pay "100 % per i primi 8 mesi; 50 % per ulteriori 4 mesi", the
company summing "le assenze dovute a più eventi morbosi".  Months of 30
days: days 1-240 in full, 241-360 at half, then none to day 420.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("cemento-calce-gesso-industria")

_CCNL = load_ccnl("cemento-calce-gesso-industria")
_NEW = SicknessEpisode("new", date(2026, 3, 2), date(2026, 3, 11))


@pytest.mark.parametrize(("months", "days"), [(0, 20), (179, 20), (180, 22), (240, 22)])
def test_two_more_days_of_ferie_beyond_fifteen_years(months: int, days: int) -> None:
    """Four weeks up to 15 years, four weeks and two days beyond."""
    assert _CCNL.work_rules is not None
    rules = _CCNL.work_rules.leave_rules
    assert rules is not None
    assert rules.annual_days(months, date(2026, 3, 1)) == Decimal(days)


def _first_day(earlier_days: int) -> tuple[Decimal, bool]:
    assert _CCNL.work_rules is not None
    sick = _CCNL.work_rules.sickness_rules
    assert sick is not None
    assert sick.cumulation is not None
    earlier_end = _NEW.started_on - timedelta(days=2)
    earlier = (
        ()
        if not earlier_days
        else (
            SicknessEpisode(
                "earlier",
                earlier_end - timedelta(days=earlier_days - 1),
                earlier_end,
            ),
        )
    )
    worker = SicknessWorker(
        seniority=SeniorityFact(60, _NEW.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(sick, sick.cumulation, _NEW, earlier, worker)
    assert (treatment.band.full_pay_days, treatment.band.comporto_days) == (240, 420)
    day = treatment.day(1, _NEW.started_on)
    return day.rate, day.beyond_comporto


@pytest.mark.parametrize(
    ("earlier", "expected"),
    [
        (0, (Decimal(1), False)),
        (239, (Decimal(1), False)),
        (240, (Decimal("0.5"), False)),
        (359, (Decimal("0.5"), False)),
        (360, (Decimal(0), False)),
        (420, (Decimal(0), True)),
    ],
    ids=["first-day", "day-240", "day-241", "day-360", "day-361", "day-421"],
)
def test_eight_months_in_full_four_at_half(
    earlier: int, expected: tuple[Decimal, bool]
) -> None:
    """Without a restart, summed days pay full, half, then none."""
    assert _first_day(earlier) == expected
