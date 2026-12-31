"""Autorimesse: the annual manual-worker target and fixed-term expiry."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("autorimesse-ic35")


def test_autorimesse_better_treatment() -> None:
    """The recognised calendar day 180 pays EUR 100, day 181 pays EUR 50."""
    work = load_ccnl("autorimesse-ic35").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    manual = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    ordinary = work.sickness_rules
    assert manual.cumulation is not None
    assert ordinary.cumulation is not None
    elapsed = SicknessEpisode(
        "prior", date(2025, 6, 1), date(2025, 6, 10), inps_recognized=True
    )
    start = date(2026, 1, 1)
    episode = SicknessEpisode(
        "current", start, start + timedelta(days=180), inps_recognized=True
    )
    own = CumulativeTreatment(
        manual, manual.cumulation, episode, (elapsed,), SicknessWorker()
    )
    common = CumulativeTreatment(
        ordinary, ordinary.cumulation, episode, (elapsed,), SicknessWorker()
    )
    assert own.day(180, start + timedelta(days=179)).rate * 100 == 100
    assert common.day(180, start + timedelta(days=179)).rate * 100 == 50
    assert own.day(181, episode.ended_on).rate * 100 == 50
    assert own.day(1, start).rate * 100 == 100


def test_autorimesse_fixed_term_expiry() -> None:
    """Art. 29 caps job protection, without re-scaling the pay bands."""
    work = load_ccnl("autorimesse-ic35").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rule = work.sickness_rules
    assert rule.cumulation is not None
    first, end, after = date(2026, 6, 29), date(2026, 6, 30), date(2026, 7, 1)
    worker = SicknessWorker(
        fixed_term=True, hired_on=date(2026, 1, 1), term_ends_on=end
    )
    episode = SicknessEpisode("injury", first, after)
    treatment = CumulativeTreatment(rule, rule.cumulation, episode, (), worker)
    paid = treatment.day(2, end)
    assert not paid.beyond_comporto
    assert paid.rate == Decimal(1)
    expired = treatment.day(3, after)
    assert expired.beyond_comporto
    assert expired.rate == Decimal(0)
