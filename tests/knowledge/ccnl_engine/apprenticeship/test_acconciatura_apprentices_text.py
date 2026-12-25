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

Minimi of March 2026: level 3, 1,472.00; level 2, 1,552.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.errors import OutOfScopeError
from ccnl_engine.inputs import Apprentice, EmploymentPeriod
from tests.knowledge.ccnl_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_FIRST, _TITLE = "gruppo_1", "gruppo_1_ridotto"
_SECOND, _THIRD = "gruppo_2", "gruppo_3"


def _pay(track: str, elapsed: int, level: str) -> Decimal:
    return commercio_run(
        ccnl_id="acconciatura-estetica-confartigianato",
        level_code=level,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        contract_type=Apprentice(months_elapsed=elapsed, track=track),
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
