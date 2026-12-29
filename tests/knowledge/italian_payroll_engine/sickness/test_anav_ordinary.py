"""ANAV art. 39 gives every employee the same ordinary sickness target.

Signed PDF pp. 52-54: for *all employees* the first six months of sickness
reach 100% net pay, the next six 50%, INPS benefit
deducted. Multiple episodes count within 36 months. For a hypothetical
€100 net daily target, Q1 and conductor C2 alike receive €1,000 in total
for a fresh ten-day episode (INPS included), and €500 after 180 counted
days in the window. Contractual months use the engine's 30-day convention.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("noleggio-autobus-conducente-anav")


@pytest.mark.parametrize("level", ["Q1", "C2"])
def test_quadro_and_conductor_have_the_same_net_targets(level: str) -> None:
    """The employer only supplies the part not already provided by INPS."""
    ccnl = load_ccnl("noleggio-autobus-conducente-anav")
    assert any(item.code == level for item in ccnl.levels)
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.net_basis
    assert sick.cumulation is not None
    episode = SicknessEpisode("current", date(2026, 2, 2), date(2026, 2, 11))
    past = SicknessEpisode("past", date(2025, 1, 1), date(2025, 6, 29))
    fresh = CumulativeTreatment(sick, sick.cumulation, episode, ())
    later = CumulativeTreatment(sick, sick.cumulation, episode, (past,))
    base = Decimal(100)
    assert sum(
        (fresh.day(i, date(2026, 2, 1 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(1000)
    assert sum(
        (later.day(i, date(2026, 2, 1 + i)).rate * base for i in range(1, 11)),
        Decimal(0),
    ) == Decimal(500)
    assert (fresh.band.full_pay_days, fresh.band.comporto_days) == (180, 360)
    assert sick.cumulation.window_years == 3
