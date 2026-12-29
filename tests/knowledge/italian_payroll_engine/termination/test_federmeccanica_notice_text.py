"""Federmeccanica 22 November 2025, the notice in an injury and after an apprenticeship.

- Sez. Quarta Tit. VI art. 1 (PDF p. 157): "L'infortunio sul lavoro sospende il
  decorso del preavviso nel caso di licenziamento".  C3, two years of service:
  one month and fifteen days, 1.5 monthly pays (p. 192), of 2,241.07 x 13 / 12
  = 2,427.83: 3,641.74 for 45 days.  Dismissal received on 31 August 2026,
  employment ended on 30 September:
  - no injury: 30 days run, 15 left, 3,641.74 x 15 / 45 = 1,213.91;
  - injured 20 August to 10 September: the notice starts on the 11th, 20 days
    run, 25 left, 2,023.19;
  - injured 10 to 20 September: 19 days run, 26 left, 2,104.12;
  - injured to 30 September: none runs, 3,641.74;
  - sickness is not named: 1,213.91; nor is a resignation.
- Apprenticeship annex art. 13 (PDF p. 227): notice "di 15 giorni decorrente
  dal termine del contratto medesimo", the apprentice's rules going on: 95% of
  C3 is 2,100.86, x 13 / 12 / 2 = 1,137.97; 5 days worked in October leave 10,
  758.64; 15 leave none.  The pay of 1-15 October is 95% too, 13 days of 26:
  1,050.43.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    SicknessEpisode,
    WorkInjuryEvent,
)
from italian_payroll_engine.inputs import Apprentice, TerminationCause
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
    paid,
    run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.inputs import WorkerCategory

_RECEIVED = NoticeIndemnityEvent(date(2026, 8, 31))
_ENDED = date(2026, 9, 30)


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize("category", [OPERAIO, IMPIEGATO], ids=["operaio", "impiegato"])
@pytest.mark.parametrize(
    ("injury", "indemnity"),
    [
        (None, "1213.91"),
        ((date(2026, 8, 20), date(2026, 9, 10)), "2023.19"),
        ((date(2026, 9, 10), date(2026, 9, 20)), "2104.12"),
        ((date(2026, 8, 20), _ENDED), "3641.74"),
    ],
    ids=["none", "before-the-notice", "during-the-notice", "throughout"],
)
def test_an_injury_suspends_the_notice_of_a_dismissal(
    category: WorkerCategory, injury: tuple[date, date] | None, indemnity: str
) -> None:
    """The days of the injury do not count in the 45."""
    injuries = () if injury is None else (WorkInjuryEvent(*injury),)
    result = run(9, _RECEIVED, *injuries, category=category, ended=_ENDED)

    assert paid(result, "_evt0") == Decimal(indemnity)


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_a_sickness_does_not_suspend_it() -> None:
    """The article on the sickness does not name the notice."""
    episode = SicknessEpisode("s", date(2026, 9, 10), date(2026, 9, 20))

    assert paid(run(9, _RECEIVED, episode, ended=_ENDED), "_evt0") == Decimal("1213.91")


@pytest.mark.census("metalmeccanico-federmeccanica")
def test_the_notice_of_a_resignation_runs_on() -> None:
    """The debt of the worker is the same with the injury or without."""
    injury = WorkInjuryEvent(date(2026, 9, 10), date(2026, 9, 20))
    quits = TerminationCause.RESIGNATION
    injured = run(9, _RECEIVED, injury, ended=_ENDED, ended_by=quits)
    healthy = run(9, _RECEIVED, ended=_ENDED, ended_by=quits)

    owed = [
        [i.message for i in r.issues if i.code == "notice_owed_by_worker"]
        for r in (injured, healthy)
    ]
    assert len(owed[0]) == 1
    assert owed[0] == owed[1]


@pytest.mark.census("metalmeccanico-federmeccanica")
@pytest.mark.parametrize("category", [OPERAIO, IMPIEGATO], ids=["operaio", "impiegato"])
@pytest.mark.parametrize(
    ("ended", "pay", "indemnity"),
    [
        (date(2026, 9, 30), "2100.86", "1137.97"),
        (date(2026, 10, 5), "323.21", "758.64"),
        (date(2026, 10, 15), "1050.43", "0"),
    ],
    ids=["at-the-term", "five-days-worked", "all-worked"],
)
def test_the_notice_at_the_end_of_the_training(
    category: WorkerCategory, ended: date, pay: str, indemnity: str
) -> None:
    """Hired on 1 October 2023 for 36 months, withdrawn at the term."""
    term = date(2026, 9, 30)
    result = run(
        ended.month,
        NoticeIndemnityEvent(term),
        category=category,
        hired=date(2023, 10, 1),
        ended=ended,
        apprentice=Apprentice(35, "professionalizzante_36", training_ends_on=term),
    )
    base = [i.amount for i in result.pay_items if i.item_id.startswith("base_salary_")]

    assert paid(result, "_evt0") == Decimal(indemnity)
    assert base == [Decimal(pay)]
