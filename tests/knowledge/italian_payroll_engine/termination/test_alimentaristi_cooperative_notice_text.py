"""Alimentari cooperative, art. 56 of the CCNL 2019-2023 (PDF p. 55).

Calendar days of a dismissal for the worker who "non hanno compiuto i 4
anni di servizio", who "hanno raggiunto i 4 anni di servizio e non i 10",
who "hanno raggiunto i 10": levels 1A and 1 60, 90, 120; 2 30, 45, 60; 3A,
3, 4, 5, 6 15, 30, 45.  "Per il caso di dimissioni i termini anzidetti sono
ridotti della metà": a half day is dropped, 22 of 45 and 7 of 15.  "Per i
lavoratori impiegati, i termini di disdetta decorrono dalla metà o dalla
fine di ciascun mese."  The renewal of 14 May 2024 leaves the article.

An act of 10 March 2026 against a service since 1 June 2025, level 4: 15
days from the 11th to the 25th for an operaio, from the 16th to the 30th for
an impiegato.  The month of art. 2121 c.c. counts each element with the extra
months that pay it: minimo, contingenza and IAR (1445.65 + 519.99 + 78.84) x
14 / 12 = 2385.2267, the EDR, out of the fourteenth, 10.33 x 13 / 12 =
11.1908; half of 2396.4175 is 1198.21.  Art. 16 (p. 25): none in
probation.  Art. 24 (p. 34): 15 days at the end of an apprenticeship.  Art.
55 B (p. 55): a dismissal for grave faults loses the indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
)

_ID = "alimentaristi-cooperative-e016"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_ACT = date(2026, 3, 10)
_OPERAIO = Leaver(_ID, "4", date(2025, 6, 1), _OP)


@pytest.mark.census("alimentaristi-cooperative-e016")
@pytest.mark.parametrize(
    ("levels", "category", "dismissal", "resignation"),
    [
        (("1A", "1"), _IM, (60, 90, 120), (30, 45, 60)),
        (("2",), _IM, (30, 45, 60), (15, 22, 30)),
        (("2",), _OP, (30, 45, 60), (15, 22, 30)),
        (("3A", "3", "4", "5"), _IM, (15, 30, 45), (7, 15, 22)),
        (("3A", "3", "4", "5", "6"), _OP, (15, 30, 45), (7, 15, 22)),
    ],
    ids=["first", "second-impiegato", "second-other", "impiegati", "operai"],
)
def test_the_days_by_level_and_service(
    levels: tuple[str, ...],
    category: WorkerCategory,
    dismissal: tuple[int, ...],
    resignation: tuple[int, ...],
) -> None:
    """The band changes on the day the fourth and the tenth year are reached."""
    for level in levels:
        for cause, days in ((_D, dismissal), (_R, resignation)):
            got = [length(_ID, level, m, category, cause) for m in (47, 48, 119, 120)]
            assert got == [(0, days[0]), (0, days[1]), (0, days[1]), (0, days[2])]


@pytest.mark.census("alimentaristi-cooperative-e016")
@pytest.mark.parametrize(
    ("category", "first", "last"),
    [(_OP, "2026-03-11", "2026-03-25"), (_IM, "2026-03-16", "2026-03-30")],
    ids=["operaio", "impiegato"],
)
def test_the_start_of_the_term(category: WorkerCategory, first: str, last: str) -> None:
    """Half a month of pay for both, from another day."""
    due = decision(
        terminate(_OPERAIO._replace(category=category), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal("1198.21")
    assert due.inputs["indemnity_months"] == Decimal("0.5")
    assert due.inputs["unworked_days"] == "15"
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_a_dismissal_for_grave_faults_owes_none() -> None:
    """Art. 55 B: "con la perdita dell'indennità di preavviso"."""
    result = terminate(_OPERAIO, _ACT, just_cause=True)

    assert decision(result, "notice_not_owed").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]


@pytest.mark.census("alimentaristi-cooperative-e016")
@pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
def test_the_probation_owes_none(cause: TerminationCause) -> None:
    """Art. 16: "senza obbligo di preavviso né di indennità"."""
    result = terminate(
        _OPERAIO._replace(hired_on=date(2026, 3, 1)),
        _ACT,
        cause,
        probation_until=date(2026, 3, 31),
    )

    assert decision(result, "notice_not_owed_in_probation").amount == 0
    assert not [i for i in result.pay_items if "notice" in i.item_id]


@pytest.mark.census("alimentaristi-cooperative-e016")
def test_the_end_of_an_apprenticeship_takes_fifteen_days() -> None:
    """Fifteen days from the end of the training, 1 to 15 April."""
    end = date(2026, 3, 31)
    worker = Leaver(_ID, "4", date(2023, 4, 1), _OP, apprentice_until(end))

    due = decision(terminate(worker, _ACT, ended=end), "notice_indemnity_due")

    assert due.inputs["unworked_days"] == "15"
    assert due.inputs["notice_last_day"] == "2026-04-15"
