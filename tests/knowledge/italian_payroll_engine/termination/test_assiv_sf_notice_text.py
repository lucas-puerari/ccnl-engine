"""Vigilanza ASSIV, fiduciary services: art. 29 of their section (2013).

PDF p. 119, page image: "giorni quindici di calendario
per il personale inquadrato ai livelli C,D, E ed F; giorni trenta [...] B;
giorni quaranta [...] A.  I termini di preavviso decorrono dalla metà o dalla
fine del mese.  [...] il recedente, datore di lavoro o lavoratore, dovrà
corrispondere all'altra parte una indennità".

By hand, hired on 1 June 2023, act of 10 March 2026, minimo x 14 / 12: A
1973.87, 2302.8483 x 40 / 30 = 3070.46; B 1796.12, 2095.47; D 1262.86,
1473.3367 / 2 = 736.67.  Art. 136 (p. 95): "nel caso di dimissioni volontarie
presentate durante il periodo per cui è previsto il divieto di licenziamento,
la lavoratrice ha diritto alle indennità di preavviso".
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.period.causes.types import NaspiCase
from italian_payroll_engine.inputs import TerminationCause
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    length,
    terminate,
)

pytestmark = pytest.mark.census("vigilanza-privata-assiv-sf")

_ID = "vigilanza-privata-assiv-sf"
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
_BOTH = pytest.mark.parametrize("cause", [_D, _R], ids=["dismissal", "resignation"])
_HIRED, _ACT = date(2023, 6, 1), date(2026, 3, 10)


@_BOTH
@pytest.mark.parametrize("months", [1, 200])
def test_the_days_of_every_level(months: int, cause: TerminationCause) -> None:
    """By level alone, whatever the service."""
    assert {lv: length(_ID, lv, months, cause=cause) for lv in "ABCDE"} == {
        "A": (0, 40),
        "B": (0, 30),
        "C": (0, 15),
        "D": (0, 15),
        "E": (0, 15),
    }


@pytest.mark.parametrize(
    ("level", "amount", "last"),
    [
        ("A", "3070.46", "2026-04-24"),
        ("B", "2095.47", "2026-04-14"),
        ("D", "736.67", "2026-03-30"),
    ],
)
def test_the_indemnity_of_a_dismissal(level: str, amount: str, last: str) -> None:
    """The days run from the 16th."""
    due = decision(terminate(Leaver(_ID, level, _HIRED), _ACT), "notice_indemnity_due")

    assert due.amount == Decimal(amount)
    assert due.inputs["notice_first_day"] == "2026-03-16"
    assert due.inputs["notice_last_day"] == last


def test_the_worker_who_resigns_owes_the_same() -> None:
    """The fifteen days of a level D, 736.67."""
    result = terminate(Leaver(_ID, "D", _HIRED), _ACT, _R)

    owed = decision(result, "notice_withheld_from_worker")
    assert owed.amount == Decimal("736.67")


def test_a_protected_resignation_is_paid_the_notice() -> None:
    """The employer pays the indemnity of a dismissal."""
    result = terminate(
        Leaver(_ID, "D", _HIRED), _ACT, _R, naspi_case=NaspiCase.PROTECTED_MATERNITY
    )

    due = decision(result, "notice_indemnity_due")
    assert due.amount == Decimal("736.67")
    assert due.inputs["protected_period"] == "true"
