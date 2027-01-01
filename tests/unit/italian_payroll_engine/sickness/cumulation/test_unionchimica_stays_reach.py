"""Hand oracles: when a hospital stay not stated could change the pay.

Unionchimica art. 45: 215 working days of comporto over 1,095 days, the stays out
of it.  From Monday 5 February to Friday 6 December 2024 there are 215 working
days; Monday 9 December is the 216th.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.sickness.cumulation.results import cumulation_report
from italian_payroll_engine.sickness.cumulation.rules import CumulativeTreatment
from italian_payroll_engine.sickness.cumulation.worker.models import SicknessWorker
from italian_payroll_engine.sickness.models import SicknessEpisode

_START = date(2024, 2, 5)
_OLD = SicknessEpisode("old", date(2019, 1, 7), date(2019, 1, 8))
_WORKER = SicknessWorker(holidays=load_national_holidays())


def _reach(last: date, *earlier: SicknessEpisode, stated: bool) -> bool:
    rules = load_ccnl("chimica-affini-pmi-unionchimica").work_rules
    assert rules is not None
    sickness = rules.sickness_rules
    assert sickness is not None
    assert sickness.cumulation is not None
    episode = SicknessEpisode(
        "long", _START, last, hospital_stays=() if stated else None
    )
    treatment = CumulativeTreatment(
        sickness, sickness.cumulation, episode, earlier, _WORKER
    )
    return cumulation_report(treatment, (_START, last)).stays_reach


@pytest.mark.parametrize(
    ("last", "stated", "reach"),
    [
        (date(2024, 12, 6), False, False),
        (date(2024, 12, 9), False, True),
        (date(2024, 12, 9), True, False),
    ],
    ids=["215th", "216th", "stated"],
)
def test_the_days_past_the_comporto_need_the_stays(
    last: date, stated: bool, reach: bool
) -> None:
    """Within the comporto a stay changes nothing."""
    assert _reach(last, stated=stated) is reach


def test_an_earlier_illness_counts_while_its_window_holds_it() -> None:
    """Of January 2024 it does; of 2019, more than 1,095 days before, not."""
    recent = SicknessEpisode("recent", date(2024, 1, 8), date(2024, 1, 9))

    assert _reach(date(2024, 12, 9), recent, stated=True)
    assert not _reach(date(2024, 12, 9), _OLD, stated=True)
