"""Building cooperatives and building PMI, impiegati: how long the place is kept.

Coop art. 99 (CCNL of 24 May 2004, CNEL 657) and PMI art. 66 (text of 15 April 2025, PDF
pp. 96-97).  One illness: six months in full up to two years of service; nine up to
six, the last three at 50%; twelve above, three at 75% and three at 50%.  Several
illnesses: nine, twelve and fifteen months, in 15, 18 and 24 for the coops, in 30 for
the PMI, which pay the first month added in full and two at 50%; the coops do not say
(our reading: in full).  Calendar months: 183, 274, 365 and 456 days.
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

pytestmark = pytest.mark.census(
    "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
)

_COOP, _PMI = "edilizia-cooperative-ancpl", "edilizia-pmi-confapi-aniem"
_BOTH = pytest.mark.parametrize("ccnl", [_COOP, _PMI], ids=["coop", "pmi"])
_START = date(2026, 1, 1)


def _day(
    ccnl: str, months: int, nth: int, *earlier: SicknessEpisode
) -> tuple[bool, Decimal]:
    """Return the ``nth`` day of an illness of an impiegato.

    Returns:
        Whether it is past the comporto, and the share of the pay.
    """
    work = load_ccnl(ccnl).work_rules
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


@_BOTH
@pytest.mark.parametrize(
    ("months", "nth", "rate"),
    [
        (23, 183, "1"),
        (24, 183, "1"),
        (24, 184, "0.5"),
        (24, 274, "0.5"),
        (72, 184, "0.75"),
        (72, 275, "0.5"),
        (72, 365, "0.5"),
    ],
)
def test_one_illness(ccnl: str, months: int, nth: int, rate: str) -> None:
    """The first and the last day of a step."""
    assert _day(ccnl, months, nth) == (False, Decimal(rate))


@_BOTH
@pytest.mark.parametrize(("months", "days"), [(23, 183), (24, 274), (72, 365)])
def test_the_place_is_kept_for_one_illness(ccnl: str, months: int, days: int) -> None:
    """The day after is past it."""
    assert not _day(ccnl, months, days)[0]
    assert _day(ccnl, months, days + 1)[0]


@pytest.mark.parametrize(
    ("ccnl", "second_month"), [(_COOP, "1"), (_PMI, "0.5")], ids=["coop", "pmi"]
)
@pytest.mark.parametrize(("months", "days"), [(23, 183), (24, 274), (72, 365)])
def test_the_three_months_of_several_illnesses(
    ccnl: str, second_month: str, months: int, days: int
) -> None:
    """After an illness of the whole single term."""
    before = SicknessEpisode(
        "b", _START - timedelta(days=days + 10), _START - timedelta(days=11)
    )
    for nth, rate in ((1, "1"), (31, "1"), (32, second_month), (91, second_month)):
        assert _day(ccnl, months, nth, before) == (False, Decimal(rate))
    assert _day(ccnl, months, 92, before)[0]
