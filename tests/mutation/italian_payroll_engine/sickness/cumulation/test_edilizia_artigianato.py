"""Building crafts, impiegati, art. 66 (print of 2025, PDF pp. 93-94): the comporto.

One illness: six months in full up to two years of service; nine up to six, the last
three at 50%; twelve above, three at 75% and three at 50%.  Several illnesses keep the
place nine, twelve and fifteen months in 12, 18 and 24, the first month added in full
and the others at 50%.  Calendar months: 183, 274, 365 and 456 days.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_START = date(2026, 1, 1)


def _day(months: int, nth: int, *earlier: SicknessEpisode) -> tuple[bool, Decimal]:
    work = load_ccnl("edilizia-artigianato-cna").work_rules
    assert work is not None
    rules = work.sickness_rules_by_category[WorkerCategory.IMPIEGATO]
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact(months, _START, SenioritySource.PAYSLIP)
    )
    episode = SicknessEpisode("e", _START, _START + timedelta(days=499))
    treatment = CumulativeTreatment(rules, rules.cumulation, episode, earlier, worker)
    result = treatment.day(nth, _START + timedelta(days=nth - 1))
    return result.beyond_comporto, result.rate


@pytest.mark.parametrize(
    ("months", "nth", "beyond", "rate"),
    [
        (23, 183, False, "1"),
        (23, 184, True, "1"),
        (24, 183, False, "1"),
        (24, 184, False, "0.5"),
        (24, 274, False, "0.5"),
        (24, 275, True, "1"),
        (72, 184, False, "0.75"),
        (72, 275, False, "0.5"),
        (72, 365, False, "0.5"),
        (72, 366, True, "1"),
    ],
)
def test_one_illness(months: int, nth: int, beyond: bool, rate: str) -> None:
    """The last and first day of a step; past the place no day is paid."""
    assert _day(months, nth) == (beyond, Decimal(rate))


@pytest.mark.parametrize(
    ("months", "days"), [(23, 183), (24, 274), (72, 365)], ids=["two", "six", "over"]
)
@pytest.mark.parametrize(
    ("nth", "rate"), [(1, "1"), (31, "1"), (32, "0.5"), (91, "0.5")]
)
def test_the_three_months_of_several_illnesses(
    months: int, days: int, nth: int, rate: str
) -> None:
    """After an illness of the whole single term: a month in full, two at half."""
    before = SicknessEpisode(
        "b", _START - timedelta(days=days + 10), _START - timedelta(days=11)
    )
    assert _day(months, nth, before) == (False, Decimal(rate))
    assert _day(months, 92, before)[0]
