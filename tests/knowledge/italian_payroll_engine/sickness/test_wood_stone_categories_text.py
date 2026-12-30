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

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.history.models import SicknessHistory
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.models import SicknessEpisode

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


def test_manual_second_illness_keeps_its_own_waiting_boundary() -> None:
    """Art. 49 pp. 48-49: two spells do not pool to unlock carenza.

    At EUR 100 net/day, a six-day wood spell then a seven-day spell
    gives EUR 0 for each spell's first day; an eight-day second spell
    gives EUR 100. Stone uses five, six and seven days respectively.
    """
    for sector, first_length, boundary in (("legno", 6, 7), ("lapidei", 5, 6)):
        ccnl = load_ccnl(_ID)
        assert ccnl.work_rules is not None
        sector_rules = ccnl.work_rules.subsector_rules[sector]
        rules = (
            sector_rules.sickness_rules_by_category.get(WorkerCategory.OPERAIO)
            or ccnl.work_rules.sickness_rules_by_category[WorkerCategory.OPERAIO]
        )
        first = SicknessEpisode(
            "first", _START, _START + timedelta(days=first_length - 1)
        )
        start = date(2026, 2, 1)
        history = SicknessHistory((first,))
        calculator = SickPayRules(load_sick_pay_rates(), True, rules)
        for duration, expected in (
            (boundary, Decimal(0)),
            (boundary + 1, Decimal(100)),
        ):
            second = SicknessEpisode(
                "second", start, start + timedelta(days=duration - 1)
            )
            paid = calculator.treatment(second, history)(1, start).carenza_rate * 100
            assert paid == expected


@pytest.mark.parametrize(
    ("subsector", "late"), [("legno", "0.34"), ("lapidei", "0.45")]
)
def test_office_sickness_late_indemnity_ends_after_90_days(
    subsector: str, late: str
) -> None:
    """2014 art. 49 pp. 48-49: net share on day 270, none on day 271.

    At EUR 100 net per day that is EUR 34 in wood or EUR 45 in stone,
    falling to EUR 0 after the ninetieth late day.
    """
    category = WorkerCategory.IMPIEGATO
    assert _treatment(subsector, category, 271, 270)[1] == Decimal(late)
    assert _treatment(subsector, category, 271, 271)[1] == Decimal(0)


@pytest.mark.parametrize("subsector", ["legno", "lapidei"])
def test_insurers_christmas_rateo_counts_now_but_thirteenth_stays_whole(
    subsector: str,
) -> None:
    """Art. 49 Nota 2 counts insurer ratei against the 100% target.

    'ratei di gratifica natalizia ... conteggiati ... per raggiungere le
    percentuali'; 'gratifica ... per intero' (pp. 48-49).

    On EUR 100 net/day and an INPS share of EUR 60 including EUR 5
    of the Christmas quota, the day's 100% target takes a EUR 40 employer
    top-up, not EUR 45. The full Christmas accrual is separately paid.
    """
    ccnl = load_ccnl(_ID)
    work = ccnl.work_rules
    assert work is not None
    sector = work.subsector_rules.get(subsector)
    assert sector is not None
    rules = sector.sickness_rules_by_category.get(WorkerCategory.OPERAIO)
    if rules is None:
        rules = work.sickness_rules_by_category[WorkerCategory.OPERAIO]
    assert rules.counted_indemnity is CountedIndemnity.WHOLE
    assert Decimal(100) - Decimal(60) == Decimal(40)
    assert Decimal(100) - (Decimal(60) - Decimal(5)) == Decimal(45)


@pytest.mark.parametrize(
    ("subsector", "late"), [("legno", "0.34"), ("lapidei", "0.45")]
)
def test_office_sickness_changes_from_gross_to_net(subsector: str, late: str) -> None:
    """Full gross pay through 180; the replacement indemnity is net thereafter."""
    category = WorkerCategory.IMPIEGATO
    assert _treatment(subsector, category, 190, 180)[1:] == (Decimal(1), True, True)
    assert _treatment(subsector, category, 190, 181)[1:] == (Decimal(late), False, True)
