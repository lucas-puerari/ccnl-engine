"""2014 signed CCNL art. 49, PDF pp. 48-49.

Wood manual workers: the first three days are covered only when illness lasts
more than seven days; stone manual workers: more than six. On days 4-180
both receive 100% net less the insurance share, while days 181-270 pay
34% net in wood and 45% net in stone. Office workers receive the whole
gross wage through day 180 and the respective net share on days 181-270.
For a EUR 100 net daily wage the late daily payments are EUR 34 and EUR 45.
"""

from datetime import date, timedelta
from decimal import Decimal

import pytest

from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.inputs import WorkerCategory
from ccnl_engine.sickness.day.models import SickPayRules
from ccnl_engine.sickness.history import SicknessHistory
from ccnl_engine.sickness.indemnity.loaders import load_sick_pay_rates
from ccnl_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_START = date(2026, 1, 1)


def _treatment(
    subsector: str, category: WorkerCategory, duration: int, day_number: int
) -> tuple[Decimal, Decimal, bool, bool]:
    """Classify one day using only the chosen sector's rule.

    Returns:
        Waiting share, treatment share, band gross flag, and net basis flag.
    """
    ccnl = load_ccnl(_ID)
    work = ccnl.work_rules
    assert work is not None
    sector = work.subsector_rules.get(subsector)
    rules = (
        (
            (sector.sickness_rules_by_category.get(category) or sector.sickness_rules)
            if sector is not None
            else None
        )
        or work.sickness_rules_by_category.get(category)
        or work.sickness_rules
    )
    assert rules is not None
    episode = SicknessEpisode("ill", _START, _START + timedelta(days=duration - 1))
    treatment = SickPayRules(load_sick_pay_rates(), True, rules)
    day = treatment.treatment(episode, SicknessHistory(()))(
        day_number, _START + timedelta(days=day_number - 1)
    )
    band = next(
        (
            band
            for band in rules.day_bands
            if band.day_from <= day_number
            and (band.day_until is None or day_number < band.day_until)
        ),
        None,
    )
    return day.carenza_rate, day.rate, bool(band and band.gross_basis), rules.net_basis


@pytest.mark.parametrize(
    ("subsector", "short", "long", "late"),
    [("legno", 7, 8, "0.34"), ("lapidei", 6, 7, "0.45")],
)
def test_manual_sickness_waiting_and_late_days(
    subsector: str, short: int, long: int, late: str
) -> None:
    """The waiting-days boundary is strictly 'superiore a', not inclusive."""
    category = WorkerCategory.OPERAIO
    assert _treatment(subsector, category, short, 1)[0] == 0
    assert _treatment(subsector, category, long, 1)[0] == 1
    assert _treatment(subsector, category, 190, 4)[1:] == (Decimal(1), False, True)
    assert _treatment(subsector, category, 190, 181)[1:] == (Decimal(late), False, True)


@pytest.mark.parametrize(
    ("subsector", "late"), [("legno", "0.34"), ("lapidei", "0.45")]
)
def test_office_sickness_changes_from_gross_to_net(subsector: str, late: str) -> None:
    """Full gross pay through 180; the replacement indemnity is net thereafter."""
    category = WorkerCategory.IMPIEGATO
    assert _treatment(subsector, category, 190, 180)[1:] == (Decimal(1), True, True)
    assert _treatment(subsector, category, 190, 181)[1:] == (Decimal(late), False, True)
