"""Laterizi 2025 renewal art. 33 (p. 10): the sick pay of a serious illness.

"Solo per i lavoratori che rientrano nelle patologie di cui sopra (con
ricorso a terapia salva vita, malattie oncologiche, ecc, ecc) [...] per 8
mesi di calendario (compresa la carenza) 100% della retribuzione netta; per
ulteriori 6 mesi di calendario (compresa la carenza) 50%."  In force from
1 October 2025: 240 days in full, 50% to day 420.  Before it, and for any
other illness, 180 days in full and 50% to day 360.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("laterizi-industria-f021")


def _rate(start: date, number: int, *, serious: bool) -> Decimal:
    work = load_ccnl("laterizi-industria-f021").work_rules
    assert work is not None
    assert work.sickness_rules is not None
    rules = work.sickness_rules.in_force(start)
    episode = SicknessEpisode(
        "episode", start, start + timedelta(days=600), serious_illness=serious
    )
    pay = SickPayRules(load_sick_pay_rates(), True, rules)
    return pay.treatment(episode, SicknessHistory(()))(
        number, start + timedelta(number - 1)
    ).rate


@pytest.mark.parametrize(
    ("number", "rate"),
    [(240, "1"), (241, "0.5"), (420, "0.5"), (421, "0")],
    ids=["day-240", "day-241", "day-420", "day-421"],
)
def test_eight_months_full_and_six_half(number: int, rate: str) -> None:
    """A serious illness from 2026: 240 days in full, 50% to day 420."""
    assert _rate(date(2026, 1, 1), number, serious=True) == Decimal(rate)


@pytest.mark.parametrize(
    ("start", "serious"),
    [(date(2026, 1, 1), False), (date(2025, 9, 1), True)],
    ids=["ordinary-illness", "before-the-renewal"],
)
def test_otherwise_six_months_full(start: date, *, serious: bool) -> None:
    """Day 181 at half pay for an ordinary illness or before October 2025."""
    assert _rate(start, 181, serious=serious) == Decimal("0.5")
