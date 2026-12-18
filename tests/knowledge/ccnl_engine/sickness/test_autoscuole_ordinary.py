"""UNASCA art. 23 ordinary sickness uses seniority-based pay bands.

Signed PDF pp. 23 and 25: up to five years, full monthly pay for three
months and half for five, summed over 24 months;
above five years full for five months and half for seven over 30 months.
INPS/INAIL benefits are subtracted, not added. The engine converts each
contractual month to 30 days. With illustrative €100 daily remuneration,
a fresh ten-day episode totals €1,000; after 90 counted days within the
window a further ten-day episode totals €500, including any INPS benefit.
"""

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.seniority.inputs import SeniorityFact, SenioritySource
from ccnl_engine.sickness.cumulation.rules import CumulativeTreatment, SicknessWorker
from ccnl_engine.sickness.models import SicknessEpisode


@pytest.mark.census("autoscuole-unasca")
def test_level_one_first_episode_and_earlier_illness_in_window() -> None:
    """The first ninety 30-day-convention days are full, later days half."""
    ccnl = load_ccnl("autoscuole-unasca")
    assert any(level.code == "1" for level in ccnl.levels)
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.cumulation is not None
    first = SicknessEpisode("first", date(2026, 4, 10), date(2026, 4, 19))
    earlier = SicknessEpisode("earlier", date(2026, 1, 1), date(2026, 3, 31))
    worker = SicknessWorker(
        seniority=SeniorityFact(12, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    fresh = CumulativeTreatment(sick, sick.cumulation, first, (), worker)
    following = CumulativeTreatment(sick, sick.cumulation, first, (earlier,), worker)
    base = Decimal(100)
    assert sum(
        (fresh.day(i, date(2026, 4, 9 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(1000)
    assert sum(
        (following.day(i, date(2026, 4, 9 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(500)
    assert (following.band.full_pay_days, following.band.comporto_days) == (90, 240)
    assert following.band.window_months == 24
    senior = SicknessWorker(
        seniority=SeniorityFact(72, date(2026, 4, 10), SenioritySource.PAYSLIP)
    )
    longer = CumulativeTreatment(sick, sick.cumulation, first, (earlier,), senior)
    assert (longer.band.full_pay_days, longer.band.comporto_days) == (150, 360)
    assert longer.band.window_months == 30
    assert longer.day(1, first.started_on).rate * base == Decimal(100)
