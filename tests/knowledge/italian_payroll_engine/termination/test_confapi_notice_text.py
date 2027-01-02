"""Unionmeccanica-Confapi 3 July 2017: what suspends the notice, and its end.

Art. 75 (p. 170): "le giornate di mancata prestazione determinano la
sospensione del periodo di preavviso"; art. 55 (p. 136): "La malattia ovvero
l'infortunio non sul lavoro sospendono il decorso del preavviso nel caso di
licenziamento".  Art. 10 (p. 48): 15 days at the end of the apprenticeship.

Level 5 with one scatto, up to five years: 45 days, 1.5 months of 2,285.84 x
13 / 12 = 2,476.33, 3,714.49.  An act of 31 August leaves 30 days worked by
30 September: 15 of 45, 1,238.16.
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
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanico-confapi")

_ACT = NoticeIndemnityEvent(date(2026, 8, 31))
_ENDED = date(2026, 9, 30)
_SICK = SicknessEpisode("s", date(2026, 9, 10), date(2026, 9, 20))


@pytest.mark.parametrize(
    "absence",
    [
        pytest.param(_SICK, id="sickness"),
        pytest.param(
            WorkInjuryEvent(date(2026, 9, 10), date(2026, 9, 20)), id="injury"
        ),
    ],
)
def test_the_days_not_worked_suspend_a_dismissal(absence: WorkEvent) -> None:
    """Eleven days: 26 of 45 are left, 3,714.49 x 26 / 45 = 2,146.15."""
    assert paid(run(9, _ACT, ended=_ENDED), "_evt0") == Decimal("1238.16")
    assert paid(run(9, _ACT, absence, ended=_ENDED), "_evt0") == Decimal("2146.15")


def test_a_resignation_keeps_its_notice_and_names_the_other_reading() -> None:
    """The worker owes 1,238.16; with the suspension it would be 2,146.15."""
    result = run(9, _ACT, _SICK, ended=_ENDED, ended_by=TerminationCause.RESIGNATION)
    told = {i.code: i for i in result.issues}

    assert "1238.16 for 15" in told["notice_owed_by_worker"].message
    reading = told["notice_resignation_suspension_reading"]
    assert "2146.15 for 26 unworked days" in reading.message
    assert not reading.blocks


@pytest.mark.parametrize(
    ("ended", "indemnity"),
    [
        pytest.param(date(2026, 9, 30), "1222.11", id="at-the-term"),
        pytest.param(date(2026, 10, 15), "0", id="all-worked"),
    ],
)
def test_the_notice_at_the_end_of_the_training(ended: date, indemnity: str) -> None:
    """15 days of (2,245.87 + 10.33) x 13 / 12 = 2,444.22, a half of it."""
    term = date(2026, 9, 30)
    result = run(
        ended.month,
        NoticeIndemnityEvent(term),
        hired=date(2023, 10, 1),
        ended=ended,
        apprentice=Apprentice(35, "professionalizzante_36", training_ends_on=term),
    )

    assert paid(result, "_evt0") == Decimal(indemnity)


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        pytest.param("8", date(2014, 1, 1), "13105.95", id="8-over-ten-years"),
        pytest.param("3", date(2019, 1, 1), "1520.59", id="3-five-to-ten"),
        pytest.param("1", date(2019, 1, 1), "923.95", id="1-five-to-ten"),
    ],
)
def test_the_indemnity_of_category_and_service(
    level: str, hired: date, indemnity: str
) -> None:
    """Art. 75 (pp. 170-171): 4, 0.67 and 0.5 mensilita by category and service.

    No day of notice worked; the mensilita is (minimo + scatti + EDR) x 13/12:
    3,024.45, 2,094.96 and 1,705.76 a month.
    """
    result = run(
        9,
        NoticeIndemnityEvent(_ENDED),
        level=level,
        hired=hired,
        ended=_ENDED,
    )

    assert paid(result, "_evt0") == Decimal(indemnity)
