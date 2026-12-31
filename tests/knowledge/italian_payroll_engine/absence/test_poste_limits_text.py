"""Poste signed 2024, Art. 41 pp. 111-112 and Art. 65 p. 141."""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.models import SeriousIllnessKind, SicknessEpisode
from tests.knowledge.italian_payroll_engine.support import regular_period

_AGREEMENT = "poste-italiane-k700"
pytestmark = pytest.mark.census("poste-italiane-k700")


@pytest.mark.parametrize(
    ("day_number", "special", "due", "beyond"),
    [
        (1, False, 100, False),
        (502, False, 100, False),
        (503, False, 0, False),
        (609, False, 0, False),
        (610, False, 0, True),
        (503, True, 100, False),
        (730, True, 100, False),
        (731, True, 0, True),
    ],
)
def test_fixed_pay_and_retention_limits(
    day_number: int, special: bool, due: int, *, beyond: bool
) -> None:
    """At €100 daily fixed pay, one full-rate day costs €100, an unpaid day €0."""
    agreement = load_ccnl(_AGREEMENT)
    assert agreement.work_rules is not None
    rules = agreement.work_rules.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    start = date(2025, 1, 1)
    today = start + timedelta(days=day_number - 1)
    kind = SeriousIllnessKind.CERTIFIED_RELATED_LIFE_SAVING_THERAPY if special else None
    episode = SicknessEpisode("current", start, today, serious_illness_kind=kind)
    treatment = CumulativeTreatment(rules, rules.cumulation, episode, ())
    result = treatment.day(day_number, today)
    assert result.rate * Decimal(100) == Decimal(due)
    assert result.beyond_comporto is beyond


def test_hourly_fixed_pay_quota() -> None:
    """Art. 65 III: (€1,381.56 + €524.86) / 156 = €12.22."""
    result = regular_period(
        ccnl_id=_AGREEMENT,
        level_code="C",
        month=7,
        events=(AbsenceEvent(date(2026, 7, 7), Decimal(1)),),
    )
    assert result.unpaid_absence_deduction == Decimal("12.22")
