"""2018 signed renewal, PDF p. 20: permanent reinsertion sickness.

The job is kept for 70 calendar days summed across all sickness episodes,
with the pay of the same category within the period. There is no lookback
in the clause: a worker hired in 2023 with 40 days of illness in 2023
and 31 days in 2026 has used 70 days on the thirtieth day in 2026.
The ordinary 365-day window remains for other permanent contracts.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.entry.term.comporto.rules import (
    with_permanent_comporto,
)
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode
from italian_payroll_engine.sickness.variant.rules import with_sickness_variant
from italian_payroll_engine.working_time.subsector.rules import with_subsector

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_HIRED = date(2023, 1, 1)
_PERIOD = date(2026, 3, 1)


def _rules(sector: str, level: str, contract: Permanent) -> SickPayRules:
    ccnl, _ = with_subsector(
        load_ccnl(_ID), sector, WorkerCategory.OPERAIO, level_code=level
    )
    ccnl = with_sickness_variant(ccnl, WorkerCategory.OPERAIO, contract, level)
    ccnl = with_permanent_comporto(ccnl, contract, _HIRED, _PERIOD, level)
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.sickness_rules is not None
    return SickPayRules(load_sick_pay_rates(), True, ccnl.work_rules.sickness_rules)


def test_day_seventy_is_kept_but_day_seventy_one_is_not() -> None:
    """70 inclusive: 1 January through 11 March is 70 days in 2026."""
    start = date(2026, 1, 1)
    episode = SicknessEpisode("first", start, start + timedelta(days=70))
    rules = _rules(
        "legno", "D", Permanent(entry_pay=True, entry_pay_clause="reinsertion")
    )
    treatment = rules.treatment(episode, SicknessHistory(()))
    kept = treatment(70, start + timedelta(days=69))
    assert not kept.beyond_comporto
    assert kept.rate == Decimal(1)
    assert treatment(71, start + timedelta(days=70)).beyond_comporto


def test_episodes_are_summed_from_the_hire_without_a_lookback() -> None:
    """40 days in 2023 plus 30 days in 2026 equals 70, then 71."""
    first = SicknessEpisode("old", _HIRED, _HIRED + timedelta(days=39))
    start = date(2026, 2, 1)
    second = SicknessEpisode("new", start, start + timedelta(days=30))
    rules = _rules(
        "lapidei", "5", Permanent(entry_pay=True, entry_pay_clause="reinsertion")
    )
    treatment = rules.treatment(second, SicknessHistory((first,)))
    assert not treatment(30, start + timedelta(days=29)).beyond_comporto
    assert treatment(31, start + timedelta(days=30)).beyond_comporto


@pytest.mark.parametrize(
    ("sector", "level", "contract"),
    [
        ("legno", "D", Permanent()),
        ("legno", "D", Permanent(entry_pay=True)),
        ("legno", "F", Permanent(entry_pay=True, entry_pay_clause="reinsertion")),
        ("lapidei", "7", Permanent(entry_pay=True, entry_pay_clause="reinsertion")),
    ],
)
def test_other_workers_keep_the_ordinary_comporto(
    sector: str, level: str, contract: Permanent
) -> None:
    """The signed article excludes wood F and stone 7; ordinary is 365."""
    rules = _rules(sector, level, contract)
    assert rules.ccnl.max_duration_days == 365
    start = date(2026, 1, 1)
    episode = SicknessEpisode("ordinary", start, start + timedelta(days=70))
    assert not rules.treatment(episode, SicknessHistory(()))(
        71, start + timedelta(days=70)
    ).beyond_comporto
