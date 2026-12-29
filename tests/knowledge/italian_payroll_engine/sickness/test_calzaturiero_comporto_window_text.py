"""Calzaturiero art. 58 B: the comporto of several illnesses in 30 months.

Renewal of 17 July 2024, PDF pp. 16-17: "Al lavoratore ammalato sarà
conservato il posto [...] per 13 mesi. L'obbligo di conservazione del posto
per l'azienda cesserà comunque ove nell'arco di 30 mesi si raggiungano i
limiti predetti anche con più malattie con esclusione, per entrambi i
limiti, dei periodi di ricovero ospedaliero"; "Il periodo di conservazione
del posto di 13 mesi è pari a 394 giorni di calendario".  The window is the
909 days up to the sick day.

- An illness of 300 days from 1 January 2025, then one from 1 March 2026:
  both in the window, so day 94 of the second is the 394th and day 95 is
  past the comporto.
- The same first illness with 30 days in hospital (1 February to 2 March
  2025): 270 days count, day 124 is the 394th and day 125 is past it.
- An illness of 300 days from 1 January 2022 is out of every window of the
  second (the 909 days up to its day 394, 29 March 2027, start on 2 October
  2024): the second illness alone reaches 394 on day 394.

Impiegati and intermedi (general rules) and operai (art. 86) share it.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.sickness.cumulation.rules import SicknessWorker
from italian_payroll_engine.sickness.cumulation.year.rules import YearTreatment
from italian_payroll_engine.sickness.models import SicknessEpisode

pytestmark = pytest.mark.census("calzaturiero-assocalzaturifici")

_WORK = load_ccnl("calzaturiero-assocalzaturifici").work_rules
assert _WORK is not None
_SECOND = date(2026, 3, 1)


def _beyond(
    category: WorkerCategory | None, nth: int, earlier: SicknessEpisode
) -> bool:
    assert _WORK is not None
    rules = (
        _WORK.sickness_rules
        if category is None
        else _WORK.sickness_rules_by_category[category]
    )
    assert rules is not None
    episode = SicknessEpisode("second", _SECOND, _SECOND + timedelta(days=499))
    year = YearTreatment(
        rules, episode, (earlier,), SicknessWorker(), lambda _i: Decimal(1)
    )
    day = _SECOND + timedelta(days=nth - 1)
    return year.day(nth, day).beyond_comporto


def _first(start: date, stay: tuple[date, date] | None = None) -> SicknessEpisode:
    return SicknessEpisode(
        "first",
        start,
        start + timedelta(days=299),
        hospital_stays=None if stay is None else (stay,),
    )


_CATEGORIES = pytest.mark.parametrize(
    "category", [None, WorkerCategory.OPERAIO], ids=["impiegati", "operai"]
)


@_CATEGORIES
@pytest.mark.parametrize(("nth", "beyond"), [(94, False), (95, True)])
def test_two_illnesses_sum_in_the_window(
    category: WorkerCategory | None, nth: int, *, beyond: bool
) -> None:
    """300 days in 2025 and 94 in 2026 reach the 394."""
    earlier = _first(date(2025, 1, 1))

    assert _beyond(category, nth, earlier) is beyond


@_CATEGORIES
@pytest.mark.parametrize(("nth", "beyond"), [(124, False), (125, True)])
def test_the_hospital_stays_leave_the_count(
    category: WorkerCategory | None, nth: int, *, beyond: bool
) -> None:
    """30 days in hospital of the first illness do not count."""
    earlier = _first(date(2025, 1, 1), (date(2025, 2, 1), date(2025, 3, 2)))

    assert _beyond(category, nth, earlier) is beyond


@_CATEGORIES
@pytest.mark.parametrize(("nth", "beyond"), [(394, False), (395, True)])
def test_an_illness_before_the_window_does_not_count(
    category: WorkerCategory | None, nth: int, *, beyond: bool
) -> None:
    """The 909 days up to 29 March 2027 start on 2 October 2024."""
    earlier = _first(date(2022, 1, 1))

    assert _beyond(category, nth, earlier) is beyond
