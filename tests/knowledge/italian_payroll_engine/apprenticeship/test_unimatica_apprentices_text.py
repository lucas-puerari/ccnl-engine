"""Informatica PMI (Unimatica): the pay, the injury and the scatti of an apprentice.

Art. 34 of the printed edition of 2021 (pp. 58-60), art. 30 of the agreement of
9 July 2018.  First period two levels under the destination, second one level,
third "la retribuzione sarà corrispondente a quella prevista per il livello di
destinazione"; 36 months in periods of 12, 30 of 10, 24 of 8; "a decorrere dal 1
gennaio 2019 sulla base del divisore 169".  Technical area: "9 livello 18 mesi 8
livello", "10 livello 18 mesi 9 livello", then the 9th for six months before the
8th.  "Per gli apprendisti assunti a tempo indeterminato l'anzianità utile [...]
degli aumenti periodici di anzianità decorre dalla data di assunzione a tempo
indeterminato."  Art. 35 (p. 83): the trainee has the pay of the last level.

2026, minimo, contingenza and EDR: level 5 2,065.18, level 6 1,941.05, level 7
1,752.42, level 8 1,656.39, level 9 1,555.04, level 10 1,426.58.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import OvertimeEvent, WorkInjuryEvent
from italian_payroll_engine.inputs import Apprentice, SeniorityFact, SenioritySource
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_RECORDS = SenioritySource.EMPLOYER_RECORDS


def _run(
    *events: WorkEvent,
    level: str = "5",
    apprentice: Apprentice | None = None,
    seniority: date | None = None,
) -> PeriodResult:
    return run(
        9,
        *events,
        ccnl="informatica-pmi-unimatica",
        level=level,
        category=IMPIEGATO,
        hired=date(2022, 1, 1),
        apprentice=apprentice,
        seniority=SeniorityFact.since(seniority, _RECORDS) if seniority else None,
        week=(39, 39),
        roles=frozenset(),
        funds=frozenset({"enfea_salute", "bilateralita_confapi"}),
    )


def _lines(result: PeriodResult, *names: str) -> list[str]:
    return [
        str(i.amount)
        for i in result.pay_items
        if any(name in i.item_id for name in names)
    ]


@pytest.mark.parametrize(
    ("track", "starts"),
    [
        pytest.param("professionalizzante_36", (0, 12, 24), id="36-months"),
        pytest.param("professionalizzante_30", (0, 10, 20), id="30-months"),
        pytest.param("professionalizzante_24", (0, 8, 16), id="24-months"),
    ],
)
def test_the_three_periods(track: str, starts: tuple[int, int, int]) -> None:
    """The pay of levels 7, 6 and 5, from the first month to the last of each."""
    ends = (starts[1] - 1, starts[2] - 1, starts[2] + starts[1] - 1)
    pay = [
        [
            _lines(_run(apprentice=Apprentice(month, track=track)), "base_salary")
            for month in months
        ]
        for months in (starts, ends)
    ]

    assert pay == [[["1752.42"], ["1941.05"], ["2065.18"]]] * 2


@pytest.mark.parametrize(
    ("level", "amount"),
    [
        pytest.param("8", "1555.04", id="9-to-8"),
        pytest.param("9", "1426.58", id="10-to-9"),
    ],
)
def test_the_automatic_path_of_the_technical_area(level: str, amount: str) -> None:
    """The level of entry for the whole 18 months."""
    for month in (0, 17):
        found = _run(level=level, apprentice=Apprentice(month))
        assert _lines(found, "base_salary") == [amount]


def test_the_levels_after_the_automatic_path() -> None:
    """The six months at the 9th are a level of the worker, as the 8th after them."""
    found = [_lines(_run(level=level), "base_salary") for level in ("9", "8")]

    assert found == [["1555.04"], ["1656.39"]]


def test_the_hour_of_an_apprentice_is_a_169th() -> None:
    """Four hours of overtime of the second period: 1,941.05 / 169 x 4 x 1.31."""
    second = Apprentice(12, track="professionalizzante_36")
    result = _run(OvertimeEvent(date(2026, 9, 8), Decimal(4)), apprentice=second)

    assert _lines(result, "evt") == ["60.18"]


def test_the_injury_of_an_apprentice_has_the_whole_pay() -> None:
    """Nine days off at 1,941.05 x 7.8 / 169 = 89.59; what the firm pays of them.

    The three waiting days, 268.76, and the six days left, 537.52, less the 388.21
    of INAIL: eight days at 60% of 1,941.05 / 169 x 39 / 6 x 13 / 12.
    """
    second = Apprentice(12, track="professionalizzante_36")
    result = _run(
        WorkInjuryEvent(date(2026, 9, 7), date(2026, 9, 18)), apprentice=second
    )

    assert _lines(result, "evt") == ["806.28", "268.76", "149.31"]


@pytest.mark.parametrize(
    ("since", "scatti"),
    [
        pytest.param(date(2024, 9, 1), ["13.43"], id="two-years"),
        pytest.param(date(2024, 9, 2), [], id="a-day-less"),
    ],
)
def test_the_scatti_run_from_the_permanent_hire(since: date, scatti: list[str]) -> None:
    """The same count starts from an earlier fixed term, when the caller says so."""
    assert _lines(_run(seniority=since), "seniority") == scatti


def test_a_trainee_has_the_last_level() -> None:
    """The caller states level 10."""
    assert _lines(_run(level="10"), "base_salary") == ["1426.58"]
