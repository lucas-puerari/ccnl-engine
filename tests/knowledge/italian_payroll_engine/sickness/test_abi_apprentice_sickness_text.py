"""Art. 36(6), signed coordinated PDF p. 86: apprentice sickness."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import Apprentice
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.rules import classify_days
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.models import (
    InpsSickPayRates,
    SickPayBand,
    SickPayCoverage,
)
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant

pytestmark = pytest.mark.census("bancari-abi")


def test_an_apprentice_keeps_full_pay_for_six_months() -> None:
    """At EUR 100/day, days 171-180 pay EUR 1,000; 181-190 pay zero.

    This is the single-episode six-month limit, not the eight-month aggregate.
    No INPS sickness indemnity is presumed for the credit sector.
    """
    ccnl = with_sickness_variant(load_ccnl("bancari-abi"), None, Apprentice(8))
    assert ccnl.work_rules is not None
    sick = ccnl.work_rules.sickness_rules
    assert sick is not None
    assert sick.after_probation == "apprentices"
    episode = SicknessEpisode("single", date(2026, 1, 1), date(2026, 7, 29))
    # The episode starts on 1 January; calendar-day 171 falls on 20 June.
    first = episode.started_on + timedelta(days=170)
    pay = SickPayRules(
        inps=InpsSickPayRates(
            carenza_days=0,
            bands=[SickPayBand(day_from=1, day_to=180, rate=Decimal("0.5"))],
            annual_max_days=180,
            coverage=(
                SickPayCoverage(covered=False, source="art. 36(6) credit sector"),
            ),
        ),
        inps_cover=False,
        ccnl=sick,
    )
    segments = classify_days(
        episode,
        (first, first + timedelta(days=19)),
        SicknessHistory(),
        pay,
    )
    whole = sum(
        (
            Decimal((segment.last - segment.first).days + 1) * segment.worker_rate * 100
            for segment in segments
        ),
        Decimal(0),
    )
    assert whole == Decimal(1000)
