"""FIAVET art. 165 c. 1 b) (signed 2019 text, pp. 64-65): the sickness top-up.

"il cento per cento della normale retribuzione per i primi tre giorni
(periodi di carenza); il settantacinque per cento della normale retribuzione
per i giorni dal quarto al ventesimo; il cento per cento della normale
retribuzione per i giorni dal ventunesimo in poi."

On a 100 daily basis: day 3 is 0 INPS + 100 employer; days 4 and 20 are 50
INPS + 25 employer; day 21 is 66.66 INPS + 33.34 employer.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("agenzie-viaggio-fiavet")


def test_the_targets_of_art_165() -> None:
    """100% for the carenza, 75% on days 4-20, 100% from day 21."""
    rules = load_ccnl("agenzie-viaggio-fiavet").work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    episode = SicknessEpisode("ordinary", date(2026, 2, 2), date(2026, 2, 28))
    pay = SickPayRules(load_sick_pay_rates(), True, rules.sickness_rules)
    treatment = pay.treatment(episode, SicknessHistory(()))
    base = Decimal(100)
    for index, inps, employer in (
        (3, Decimal(0), Decimal(100)),
        (4, Decimal(50), Decimal(25)),
        (20, Decimal(50), Decimal(25)),
        (21, Decimal("66.66"), Decimal("33.34")),
    ):
        day = date.fromordinal(episode.started_on.toordinal() + index - 1)
        target = (
            treatment(index, day).carenza_rate
            if index == 3
            else treatment(index, day).rate
        )
        assert target * base == inps + employer
        assert inps == base * (Decimal(0) if index == 3 else pay.inps.band_rate(index))
    assert pay.target_rate(20) == Decimal("0.75")
    assert pay.target_rate(21) == Decimal(1)
