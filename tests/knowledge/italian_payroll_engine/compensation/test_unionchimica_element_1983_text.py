"""Chimica PMI art. 22 (testo 2010, PDF p. 156): the element whose amount is not held.

"Per i lavoratori inquadrati nei parametri E, F, e G 'l'elemento aggiuntivo della
retribuzione' di cui all'art. 17 del CCNL 07.04.1983 viene trasformato, con decorrenza
dal 06.02.1987, in 'elemento aggiuntivo ad personam'": who was in service at those
levels before that day keeps it.  No signed text found prints its amount: the run of
such a worker is not payable and says that the element is due.
"""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.inputs import SeniorityFact, SenioritySource, WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

_CCNL = "chimica-affini-pmi-unionchimica"
_ID = f"{_CCNL}/element_1983_ad_personam"
_BEFORE, _DAY = date(1987, 2, 5), date(1987, 2, 6)


def _month(
    level: str,
    hired: date,
    *,
    recognised: date | None = None,
    keeps: bool | None = None,
    thirteenth: bool = False,
) -> PeriodResult:
    category = {"D": WorkerCategory.OPERAIO, "H": WorkerCategory.QUADRO}
    return run(
        12 if thirteenth else 9,
        ccnl=_CCNL,
        level=level,
        category=category.get(level, WorkerCategory.IMPIEGATO),
        hired=hired,
        seniority=SeniorityFact.since(
            recognised or hired, SenioritySource.EMPLOYER_RECORDS
        ),
        company_premium=True,
        subsector="chimica",
        legacy_element=keeps,
        thirteenth=thirteenth,
    )


def _stops(month: PeriodResult) -> list[str]:
    """Return what names the element among the blockers.

    Returns:
        The detail of each blocker on it.
    """
    return [
        str(b.detail)
        for b in month.assurance.blockers
        if b.detail in {_ID, "legacy_pay_element"}
    ]


@pytest.mark.parametrize("level", ["E", "F", "G"])
@pytest.mark.parametrize("thirteenth", [False, True], ids=["month", "thirteenth"])
def test_who_was_in_service_the_day_before_is_not_payable(
    level: str, *, thirteenth: bool
) -> None:
    """The run names art. 17 of 1983, says the element is due and pays none."""
    month = _month(level, _BEFORE, thirteenth=thirteenth)

    assert _stops(month) == [_ID]
    assert not month.is_payable
    text = next(x.summary for x in month.assurance.limitations if x.id == _ID)
    assert "art. 17 of the CCNL of 7 April 1983" in text
    assert "its amount is not held" in text
    assert not [i for i in month.pay_items if "AGG_PERSONALE" in i.item_id]


@pytest.mark.parametrize(
    ("level", "hired"),
    [("E", _DAY), ("F", _DAY), ("G", _DAY), ("D", _BEFORE), ("H", _BEFORE)],
)
def test_the_others_are_not_concerned(level: str, hired: date) -> None:
    """Hired from the day itself, or at a level the clause does not name."""
    assert _stops(_month(level, hired)) == []


def test_a_recognised_seniority_alone_asks_the_fact() -> None:
    """Hired in 1995 with a service recognised from 1980: the run does not guess."""
    hired, since = date(1995, 1, 1), date(1980, 1, 1)

    asked = _month("F", hired, recognised=since)
    kept = _month("F", hired, recognised=since, keeps=True)
    without = _month("F", hired, recognised=since, keeps=False)

    assert _stops(asked) == ["legacy_pay_element"]
    message = next(i.message for i in asked.issues if i.fact == "legacy_pay_element")
    assert "art. 17 of the CCNL of 7 April 1983" in message
    assert _stops(kept) == [_ID]
    assert _stops(without) == []


def test_who_had_another_level_in_1987_says_so() -> None:
    """Hired in 1985 at D and now at F: the element was never due."""
    assert _stops(_month("F", date(1985, 1, 1), keeps=False)) == []
