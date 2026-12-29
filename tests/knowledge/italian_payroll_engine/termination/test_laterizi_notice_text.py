"""Laterizi e manufatti cementizi, arts. 83 and 96.

- Operai (art. 83, PDF p. 76 of the text of 12 February 2020), any day: 6
  working days up to 5 years, 8 over 5 and up to 10, 10 over 10.  The
  renewal of 31 May 2022 (PDF p. 11) prints the article again with "In caso
  di dimissioni i periodi di cui sopra sono ridotti della metà" struck out:
  a resignation owes the same days;
- impiegati (art. 96, pp. 81-82), either party, from the middle or the end
  of the month: A and AS 2, 3, 4 months, B1 and C1 1 and a half, 2, 2 and a
  half, D1 and E1 1, 1 and a half, 2; under 5 years, "hanno raggiunto i 5
  anni di servizio e non i 10", "hanno raggiunto i 10".

By hand, level D hired on 1 June 2025, act of 10 March 2026: (1379.12 +
515.99 + 10.33) x 13 / 12 = 2064.2267 a month; operaio on five days 6 / 22 =
562.97, from the 11th to the 18th; impiegato one month, 2064.23, from the
16th to 15 April.

Art. 9 (p. 25): 15 days at the end of an apprenticeship.  Arts. 33 and
63 (pp. 51, 69): the indemnity of a dismissal past the comporto and of a
closure, with the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.inputs import DismissalGround
from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    apprentice_until,
    decision,
    length,
    terminate,
    tfr_quota,
)

_ID = "laterizi-industria-f021"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)
_OPERAIO = Leaver(_ID, "D", _HIRED, _OP)


@pytest.mark.census("laterizi-industria-f021")
@_BOTH
def test_the_working_days_of_the_operai(cause: TerminationCause) -> None:
    """The same days for either party since the renewal of 2022."""
    levels = ("B", "CS", "C", "D", "E", "F")

    assert {
        lv: tuple(length(_ID, lv, m, _OP, cause) for m in (60, 120, 121))
        for lv in levels
    } == dict.fromkeys(levels, ((0, 6), (0, 8), (0, 10)))


@pytest.mark.census("laterizi-industria-f021")
@_BOTH
def test_the_months_of_the_impiegati(cause: TerminationCause) -> None:
    """The band changes on the day the fifth and the tenth year are reached."""
    services = (59, 60, 119, 120)
    high = ((2, 0), (3, 0), (3, 0), (4, 0))
    middle = ((1, 15), (2, 0), (2, 0), (2, 15))
    low = ((1, 0), (1, 15), (1, 15), (2, 0))

    assert {
        lv: tuple(length(_ID, lv, m, _IM, cause) for m in services)
        for lv in ("ASQ", "AS", "A", "B", "C", "D", "E")
    } == {
        "ASQ": high,
        "AS": high,
        "A": high,
        "B": middle,
        "C": middle,
        "D": low,
        "E": low,
    }
    assert length(_ID, "D", 59, _IM, cause, part_month=True) == (1, 0)


@pytest.mark.census("laterizi-industria-f021")
@pytest.mark.parametrize(
    ("category", "amount", "first", "last"),
    [
        (_OP, "562.97", "2026-03-11", "2026-03-18"),
        (_IM, "2064.23", "2026-03-16", "2026-04-15"),
    ],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity(
    category: WorkerCategory, amount: str, first: str, last: str
) -> None:
    """Six working days for the operaio, one month for the impiegato."""
    due = decision(
        terminate(Leaver(_ID, "D", _HIRED, category), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == first
    assert due.inputs["notice_last_day"] == last


@pytest.mark.census("laterizi-industria-f021")
def test_the_operaio_who_resigns_owes_the_six_days() -> None:
    """The whole 562.97, not half."""
    owed = decision(terminate(_OPERAIO, _ACT, _R), "notice_withheld_from_worker")

    assert owed.amount == Decimal("562.97")


@pytest.mark.census("laterizi-industria-f021")
@pytest.mark.parametrize(
    "ground", [DismissalGround.INCAPACITY, DismissalGround.CLOSURE], ids=str
)
def test_the_comporto_and_the_closure_pay_the_indemnity(
    ground: DismissalGround,
) -> None:
    """Arts. 33 and 63: the treatment of a dismissal, notice included."""
    result = terminate(_OPERAIO, _ACT, ground=ground)

    assert decision(result, "notice_indemnity_due").amount == Decimal("562.97")
    assert tfr_quota(result) > 0


@pytest.mark.census("laterizi-industria-f021")
def test_the_end_of_an_apprenticeship_takes_fifteen_days() -> None:
    """Fifteen days from the end of the training, 1 to 15 April."""
    end = date(2026, 3, 31)
    worker = Leaver(_ID, "D", date(2023, 4, 1), _OP, apprentice_until(end))

    due = decision(terminate(worker, _ACT, ended=end), "notice_indemnity_due")

    assert due.inputs["unworked_days"] == "15"
    assert due.inputs["notice_last_day"] == "2026-04-15"
