"""Laterizi artt. 77 and 93 (signed CCNL of 12 February 2020, pp. 74, 80-81).

"per 6 mesi di calendario (compresa la carenza): 100% della retribuzione
netta; per ulteriori 6 mesi di calendario (compresa la carenza): 50% della
retribuzione netta", the absences summed over the last 30 months: 180 days
at the full net pay, then 180 at 50%, nothing from day 361.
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

_START = date(2026, 1, 1)


@pytest.mark.parametrize(
    ("number", "rate"),
    [(1, "1"), (180, "1"), (181, "0.5"), (360, "0.5"), (361, "0")],
    ids=["day-1", "day-180", "day-181", "day-360", "day-361"],
)
def test_six_months_full_and_six_half(number: int, rate: str) -> None:
    """The full net pay for 180 days, half of it after."""
    rules = load_ccnl("laterizi-industria-f021").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    assert rules.sickness_rules.net_basis is True
    pay = SickPayRules(load_sick_pay_rates(), True, rules.sickness_rules)
    episode = SicknessEpisode("episode", _START, date(2027, 6, 30))
    day = pay.treatment(episode, SicknessHistory(()))(
        number, _START + timedelta(number - 1)
    )
    assert day.rate == Decimal(rate)
