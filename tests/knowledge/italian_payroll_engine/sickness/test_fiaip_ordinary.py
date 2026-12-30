"""FIAIP arts. 136-137, signed text pp. 84-85: 180 days in a calendar year.

The first three days reach 100% net, days 4-20 reach 85% net and day 21
onward reaches 100% net. INPS pays 50% on days 4-20, two thirds from
21; the employer pays the difference, not another full allowance. With an
illustrative €100 net AND gross daily basis and no contribution gross-up,
day 3 has €0 INPS + €100 employer, days 4 and 20 €50 INPS + €35
employer, and day 21 €66.66 INPS + €33.34 employer (the statutory
bundle represents two thirds as 0.6666).
Real payroll uses the net-basis contribution reconciliation, not that
simplifying equal-base illustration.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode


@pytest.mark.census("agenti-immobiliari-fiaip")
def test_level_ii_ordinary_inps_recognised_day_targets() -> None:
    """The CCNL target minus the quoted statutory shares yields the top-up."""
    ccnl = load_ccnl("agenti-immobiliari-fiaip")
    assert any(level.code == "II" for level in ccnl.levels)
    rules = ccnl.work_rules
    assert rules is not None
    assert rules.sickness_rules is not None
    sick = rules.sickness_rules
    assert sick.net_basis
    assert sick.comporto_calendar_year
    episode = SicknessEpisode("ordinary", date(2026, 2, 7), date(2026, 2, 27))
    pay = SickPayRules(load_sick_pay_rates(), True, sick)
    treatment = pay.treatment(episode, SicknessHistory(()))
    base = Decimal(100)
    for index, inps, employer in (
        (3, Decimal(0), Decimal(100)),
        (4, Decimal(50), Decimal(35)),
        (20, Decimal(50), Decimal(35)),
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
    assert sick.max_duration_days == 180
    assert pay.target_rate(20) == Decimal("0.85")
    assert pay.target_rate(21) == Decimal(1)
