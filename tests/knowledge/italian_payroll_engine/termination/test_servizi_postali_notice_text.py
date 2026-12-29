"""Servizi postali in appalto FISE, art. 42 (PDF pp. 57-58).

"OPERAI: [...] un preavviso di sei giorni lavorativi", for a dismissal and
a resignation.  "IMPIEGATI", up to 5 years, over 5 and up to 10, over 10:
1st level 2, 3, 4 months and 15 days; 2nd 1 month and 15 days, 2, 2 and 15;
3rd and 4th 1, 1 and 15, 2.  "2. I termini di disdetta decorrono dalla metà
o dalla fine di ciascun mese."

By hand, level 4 hired on 1 June 2025, act of 10 March 2026, from the 16th:
(1409.19 + 10.33) x 14 / 12 = 1656.1067 a month;

- operaio on five days: 6 / 22 = 451.67, to Monday 23 March;
- impiegato: one month, 1656.11, to 15 April.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import TerminationCause, WorkerCategory
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
    tfr_quota,
)

_ID = "servizi-postali-appalto-fise"
_OP, _IM = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
_BOTH = pytest.mark.parametrize(
    "cause",
    [TerminationCause.DISMISSAL, TerminationCause.RESIGNATION],
    ids=["dismissal", "resignation"],
)
_HIRED, _ACT = date(2025, 6, 1), date(2026, 3, 10)


@_BOTH
def test_the_six_days_of_the_operai(cause: TerminationCause) -> None:
    """Every level an operaio is classified at, whatever the service."""
    levels = ("2", "3S", "3", "4S", "4", "5")

    assert {
        (lv, m): length(_ID, lv, m, _OP, cause) for lv in levels for m in (1, 200)
    } == {(lv, m): (0, 6) for lv in levels for m in (1, 200)}


@_BOTH
def test_the_months_of_the_impiegati(cause: TerminationCause) -> None:
    """Each cell of the table; the 4 Super holds autisti only (art. 5, p. 17)."""
    low = ((1, 0), (1, 15), (2, 0))

    assert {
        lv: tuple(length(_ID, lv, m, _IM, cause) for m in (60, 120, 121))
        for lv in ("1", "2", "3", "4S", "4")
    } == {
        "1": ((2, 15), (3, 15), (4, 15)),
        "2": ((1, 15), (2, 0), (2, 15)),
        "3": low,
        "4S": (None, None, None),
        "4": low,
    }


@pytest.mark.parametrize(
    ("category", "amount", "last"),
    [(_OP, "451.67", "2026-03-23"), (_IM, "1656.11", "2026-04-15")],
    ids=["operaio", "impiegato"],
)
def test_the_indemnity(category: WorkerCategory, amount: str, last: str) -> None:
    """Both categories start from the 16th."""
    due = decision(
        terminate(Leaver(_ID, "4", _HIRED, category), _ACT), "notice_indemnity_due"
    )

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == last


def test_the_indemnity_is_in_the_tfr_base() -> None:
    """The quota grows by 451.67 / 13.5, 33.46, less 0.50%, 2.26."""
    worker = Leaver(_ID, "4", _HIRED, _OP)
    grown = tfr_quota(terminate(worker, _ACT)) - tfr_quota(
        terminate(worker, _ACT, just_cause=True)
    )

    assert abs(grown - Decimal("31.20")) <= Decimal("0.02")


def test_the_article_sets_no_term_for_an_impiegato_of_level_5() -> None:
    """The run says so and pays nothing."""
    result = terminate(Leaver(_ID, "5", _HIRED, _IM), _ACT)

    assert [i.code for i in result.issues if "notice" in i.code] == [
        "notice_band_missing"
    ]
    assert not [i for i in result.pay_items if "notice" in i.item_id]
