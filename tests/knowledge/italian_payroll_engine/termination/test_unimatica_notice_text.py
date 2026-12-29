"""Informatica PMI (Unimatica): the notice of the impiegati and of the operai.

Art. 74 of the agreement of 9 July 2018 (pp. 81-83), art. 82 of the printed
edition: by level and service, "dal 1° o dal 15° giorno di ciascun mese"; "La
retribuzione corrisposta in caso di preavviso viene computata nella
retribuzione annua ai fini del trattamento di fine rapporto".  Operai, art. 74
of the printed edition (p. 116): "un preavviso di n. 2 settimane", the pay "delle
ore lavorative mancanti".

Level 5 hired on 1 January 2020 and dismissed on 30 June 2026 without notice:
2,105.47 x 13 / 12 = 2,280.93 a month.

- Impiegato, a month and a half: 3,421.39.
- Operaio, two weeks of 39 hours: 2,280.93 x 78 / 169 = 1,052.74.

The TFR of the six months has the indemnity for the impiegato alone.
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

_ID = "informatica-pmi-unimatica"
_I, _O, _Q = WorkerCategory.IMPIEGATO, WorkerCategory.OPERAIO, WorkerCategory.QUADRO
_ACT = date(2026, 6, 30)
_HIRED = date(2020, 1, 1)
_RESIGNATION = TerminationCause.RESIGNATION
_TECHNICAL = frozenset({"area_tecnica"})

pytestmark = pytest.mark.census("informatica-pmi-unimatica")


@pytest.mark.parametrize("cause", [TerminationCause.DISMISSAL, _RESIGNATION])
@pytest.mark.parametrize(
    ("levels", "expected"),
    [
        pytest.param("1 2", [(2, 15), (3, 15), (4, 15)], id="group-a"),
        pytest.param("3 4", [(1, 15), (2, 0), (2, 15)], id="group-b"),
        pytest.param("5 6 7 8 9 10", [(1, 0), (1, 15), (2, 0)], id="group-c"),
    ],
)
def test_the_notice_of_the_impiegati(
    levels: str, expected: list[tuple[int, int]], cause: TerminationCause
) -> None:
    """Up to five years, up to ten and beyond, for both parties."""
    for level in levels.split():
        found = [length(_ID, level, months, _I, cause) for months in (60, 120, 121)]
        assert found == expected


def test_a_quadro_has_the_notice_of_the_first_group() -> None:
    """Art. 86: "Al Quadro si applica la normativa [...] per gli impiegati"."""
    assert length(_ID, "Q", 61, _Q) == (3, 15)


@pytest.mark.parametrize(
    ("level", "expected"),
    [
        pytest.param("Q", [(4, 0), (4, 15)], id="quadro"),
        pytest.param("2", [(4, 0), (4, 15)], id="level-2"),
        pytest.param("3", [(3, 0), (3, 15)], id="level-3"),
        pytest.param("5", [(1, 15), (2, 0)], id="level-5-general-terms"),
    ],
)
def test_the_resignation_in_the_technical_area(
    level: str, expected: list[tuple[int, int]]
) -> None:
    """Its own table up to the third level; a dismissal has the general one."""
    category = _Q if level == "Q" else _I
    found = [
        length(_ID, level, months, category, _RESIGNATION, roles=_TECHNICAL)
        for months in (120, 121)
    ]

    assert found == expected
    assert length(_ID, level, 120, category, roles=_TECHNICAL) == length(
        _ID, level, 120, category
    )


def test_the_indemnity_of_an_impiegato_runs_from_the_first_of_the_month() -> None:
    """A month and a half to 15 August, in the TFR base."""
    result = terminate(Leaver(_ID, "5", _HIRED, _I), _ACT)
    found = decision(result, "notice_indemnity_due")

    assert found.amount == Decimal("3421.39")
    assert found.inputs["notice_first_day"] == "2026-07-01"
    assert found.inputs["notice_last_day"] == "2026-08-15"


def test_the_indemnity_of_an_operaio_is_two_weeks_of_work() -> None:
    """78 hours of 169, from Monday 6 July, out of the TFR base.

    Both quotas hold a month of ferie paid at the end: 2,105.47 x 1.875 x 7.8 / 169
    = 182.20, and the month of the 16 and 32 hours of permits, 4 hours at
    2,105.47 / 169 = 49.83: over 13.5 less the 0.50%, about 12.59 and 3.44.
    """
    result = terminate(Leaver(_ID, "5", _HIRED, _O), _ACT)
    found = decision(result, "notice_indemnity_due")
    clerk = terminate(Leaver(_ID, "5", _HIRED, _I), _ACT)

    assert found.amount == Decimal("1052.74")
    assert found.inputs["notice_first_day"] == "2026-07-06"
    assert tfr_quota(result) == Decimal("228.91")
    assert tfr_quota(clerk) == Decimal("470.51")


@pytest.mark.parametrize(
    ("roles", "owed"),
    [
        pytest.param(frozenset[str](), "10164.70", id="training"),
        pytest.param(
            frozenset({"formazione_certificata"}), "15247.05", id="certified-training"
        ),
    ],
)
def test_a_training_lengthens_the_resignation(roles: frozenset[str], owed: str) -> None:
    """Level 3: 2 + 2 months, or 2 + 4, of (2,302.32 + 43.38) x 13 / 12 = 2,541.18."""
    result = terminate(
        Leaver(_ID, "3", _HIRED, _I, roles=roles),
        _ACT,
        _RESIGNATION,
        training_hours=Decimal(20),
    )
    found = decision(result, "notice_withheld_from_worker")

    assert found.inputs["owed_by_worker"] == Decimal(owed)
