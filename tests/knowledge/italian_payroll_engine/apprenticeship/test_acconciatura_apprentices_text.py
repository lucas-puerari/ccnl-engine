"""Acconciatura art. 25, renewal of 20 May 2024: the pay of the apprentices.

PDF p. 6, percentages of the "retribuzione contrattuale" of the level of destination
from 1 October 2024, by half-year:

- first group, five years: 70 70 70 78 85 85 90 90 95 100;
- the same with a school title, four years and a half: 70 70 70 78 85 85 90 90 100;
- second group, eighteen months: 70 80 100;
- third group, the impiegati, three years: 70 70 70 78 85 85.

Point 7 (p. 5): never more than the net pay of a worker of the level: 1,472.00 x (1 -
9.19%) / (1 - 5.84%) = 1,419.63.  Point 6 (p. 4): level 3, "ad esclusione degli
impiegati che vengono inquadrati a partire dal 2° livello".

Point 6-bis (pp. 4-5): the training is extended by the suspensions of "almeno 60 giorni
di calendario", adding up those "di almeno 10 giorni consecutivi".  Point 5 (p. 4): the
months with another firm count, with a break of twelve months at most.  Point 6 (p. 4):
three years at most in the small and medium firms that are not artisan.

Minimi of March 2026: level 3, 1,472.00; level 2, 1,552.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.errors import MissingRequiredFactError, OutOfScopeError
from italian_payroll_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_FIRST, _TITLE = "gruppo_1", "gruppo_1_ridotto"
_SECOND, _THIRD = "gruppo_2", "gruppo_3"


def _pay(track: str, elapsed: int, level: str, **facts: Any) -> Decimal:  # noqa: ANN401
    return commercio_run(
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code=level,
        employment_period=EmploymentPeriod(facts.pop("hired", date(2026, 1, 1))),
        contract_type=Apprentice(months_elapsed=elapsed, track=track, **facts),
    ).period_gross


@pytest.mark.parametrize(
    ("track", "elapsed", "pay"),
    [
        (_FIRST, 0, "1030.40"),
        (_FIRST, 17, "1030.40"),
        (_FIRST, 18, "1148.16"),
        (_FIRST, 24, "1251.20"),
        (_FIRST, 35, "1251.20"),
        (_FIRST, 36, "1324.80"),
        (_FIRST, 47, "1324.80"),
        (_FIRST, 48, "1398.40"),
        (_FIRST, 54, "1419.63"),
        (_TITLE, 17, "1030.40"),
        (_TITLE, 18, "1148.16"),
        (_TITLE, 24, "1251.20"),
        (_TITLE, 36, "1324.80"),
        (_TITLE, 47, "1324.80"),
        (_TITLE, 48, "1419.63"),
        (_SECOND, 5, "1030.40"),
        (_SECOND, 6, "1177.60"),
        (_SECOND, 12, "1419.63"),
        (_THIRD, 17, "1086.88"),
        (_THIRD, 18, "1211.09"),
        (_THIRD, 24, "1319.78"),
        (_THIRD, 35, "1319.78"),
    ],
)
def test_the_share_of_each_half_year(track: str, elapsed: int, pay: str) -> None:
    """The month after ``elapsed``, at the first and the last of a percentage."""
    level = "2" if track == _THIRD else "3"

    assert _pay(track, elapsed, level) == Decimal(pay)


@pytest.mark.parametrize(("track", "level"), [(_FIRST, "2"), (_THIRD, "3")])
def test_the_level_a_group_leads_to(track: str, level: str) -> None:
    """The run stops at the other level."""
    with pytest.raises(OutOfScopeError):
        _pay(track, 0, level)


@pytest.mark.parametrize(
    ("suspensions", "pay"),
    [
        ((), "1472.00"),
        ((59,), "1472.00"),
        ((60,), "1419.63"),
        ((20, 20, 20), "1419.63"),
        ((20, 20, 19), "1472.00"),
        ((51, 9), "1472.00"),
    ],
    ids=["none", "59", "60", "three-periods", "three-short", "one-of-nine"],
)
def test_the_suspensions_of_sixty_days(suspensions: tuple[int, ...], pay: str) -> None:
    """Eighteen months end on 28 February 2026: March is of the third half-year or not.

    Hired from the benefit of unemployment, the cap of the training does not go on.
    """
    paid = _pay(
        _SECOND,
        18,
        "3",
        hired=date(2024, 9, 1),
        suspension_days=suspensions,
        hired_on_unemployment_benefit=True,
    )

    assert paid == Decimal(pay)


def test_the_end_of_the_months_asks_for_the_suspensions() -> None:
    """The run does not guess that there was none."""
    with pytest.raises(MissingRequiredFactError):
        _pay(_SECOND, 18, "3", hired=date(2024, 9, 1))


@pytest.mark.parametrize(
    ("track", "elapsed", "end", "pay"),
    [
        (_FIRST, 20, date(2029, 6, 30), "1148.16"),
        (_FIRST, 60, date(2026, 2, 28), "1472.00"),
        (_FIRST, 36, date(2026, 2, 28), "1472.00"),
        (_FIRST, 35, date(2026, 3, 31), "1251.20"),
    ],
    ids=["served-elsewhere", "ended-early", "three-years", "last-month-of-three-years"],
)
def test_the_end_of_the_training_the_caller_states(
    track: str, elapsed: int, end: date, pay: str
) -> None:
    """The months served elsewhere set the half-year; the date ends the training."""
    paid = _pay(
        track,
        elapsed,
        "3",
        training_ends_on=end,
        hired_on_unemployment_benefit=True,
    )

    assert paid == Decimal(pay)
