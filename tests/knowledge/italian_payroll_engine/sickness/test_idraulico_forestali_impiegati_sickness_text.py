"""Sistemazione idraulico-forestale, impiegati: art. 44 A (CCNL 2021-2024).

PDF pp. 75-76, unchanged by the renewal of 4 December 2025: "conservazione
del posto per un periodo massimo di 12 mesi, anche per più eventi,
nell'arco degli ultimi 24 mesi"; "Corresponsione stipendio mensile fino a
mesi [...] mezzo stipendio mensile fino a mesi: a) inferiore a 5 anni 3 3;
b) da 5 a 10 anni 5 5; c) oltre i 10 anni 6 6"; "i periodi di sospensione
per malattia si sommano quando si verificano nell'arco di tempo di 12 mesi".
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from italian_payroll_engine.sickness.cumulation.rules import (
    CumulativeTreatment,
    SicknessWorker,
)
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("sistemazioni-idraulico-forestali-impiegati")

_START = date(2026, 1, 1)
_HALF = Decimal("0.50")


def _day(
    months: int,
    number: int,
    episode: SicknessEpisode,
    earlier: tuple[SicknessEpisode, ...] = (),
) -> tuple[Decimal, bool]:
    work = load_ccnl("sistemazioni-idraulico-forestali-impiegati").work_rules
    assert work is not None
    rules = work.sickness_rules
    assert rules is not None
    assert rules.cumulation is not None
    worker = SicknessWorker(
        seniority=SeniorityFact(months, episode.started_on, SenioritySource.PAYSLIP)
    )
    treatment = CumulativeTreatment(rules, rules.cumulation, episode, earlier, worker)
    day = treatment.day(number, episode.started_on + timedelta(days=number - 1))
    return day.rate, day.beyond_comporto


_LONG = SicknessEpisode("a", _START, _START + timedelta(days=500))


@pytest.mark.parametrize(
    ("months", "number", "expected"),
    [
        (0, 91, (Decimal(1), False)),
        (0, 92, (_HALF, False)),
        (0, 183, (_HALF, False)),
        (0, 184, (Decimal(0), False)),
        (60, 152, (Decimal(1), False)),
        (60, 153, (_HALF, False)),
        (60, 304, (_HALF, False)),
        (60, 305, (Decimal(0), False)),
        (120, 183, (Decimal(1), False)),
        (120, 184, (_HALF, False)),
        (120, 365, (_HALF, False)),
    ],
    ids=[
        "under-5-years-day-91",
        "under-5-years-day-92",
        "under-5-years-day-183",
        "under-5-years-day-184",
        "5-to-10-years-day-152",
        "5-to-10-years-day-153",
        "5-to-10-years-day-304",
        "5-to-10-years-day-305",
        "over-10-years-day-183",
        "over-10-years-day-184",
        "over-10-years-day-365",
    ],
)
def test_full_then_half_pay_by_seniority(
    months: int, number: int, expected: tuple[Decimal, bool]
) -> None:
    """3+3, 5+5 or 6+6 months of 365/12 days by seniority."""
    assert _day(months, number, _LONG) == expected


def test_the_job_is_kept_for_365_days() -> None:
    """Day 366 of sickness in 24 months is past the comporto."""
    assert _day(0, 366, _LONG) == (Decimal(0), True)


def test_the_pay_sums_the_sickness_of_twelve_months() -> None:
    """90 days to March, then June: the 91st day in full, the 92nd at half."""
    earlier = SicknessEpisode("a", _START, date(2026, 3, 31))
    later = SicknessEpisode("b", date(2026, 6, 1), date(2026, 8, 30))

    assert [_day(0, n, later, (earlier,))[0] for n in (1, 2)] == [Decimal(1), _HALF]


def test_an_absence_older_than_twelve_months_drops_out() -> None:
    """Sick from January to March 2026: a new illness of 2027 starts in full."""
    earlier = SicknessEpisode("a", _START, date(2026, 3, 31))
    later = SicknessEpisode("b", date(2027, 4, 1), date(2027, 4, 10))

    assert _day(0, 1, later, (earlier,))[0] == Decimal(1)
