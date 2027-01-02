"""Informatica PMI (Unimatica): the union dues, the fines and the study permits.

Printed edition of 9 March 2021.  Art. 21 (p. 40): "nella misura dell'1% sullo
stipendio o salario contrattuale [...] ogni mese".  Art. 61 (p. 105): "multa non
superiore a 3 ore di normale retribuzione".  Art. 50 (p. 96): "un massimo di 150
ore pro-capite per triennio".  Art. 51 (p. 97): "permessi retribuiti, per esigenze
di studio, nella misura di una settimana di calendario all'anno".

Level 5 in September 2026: 2,065.18, with three scatti 2,105.47, an hour of 169
12.4584.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    DisciplinaryFineEvent,
    StudyPermitEvent,
    TravelAllowanceEvent,
)
from italian_payroll_engine.leave.study.models import StudyPermitKind
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, run

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("informatica-pmi-unimatica")

_DAY = date(2026, 9, 15)


def _run(
    *events: WorkEvent,
    month: int = 9,
    hours: int = 39,
    dues: date | None = None,
    thirteenth: bool = False,
) -> PeriodResult:
    return run(
        month,
        *events,
        ccnl="informatica-pmi-unimatica",
        level="5",
        category=IMPIEGATO,
        hired=date(2020, 1, 1),
        week=(hours, 39),
        dues_from=dues,
        thirteenth=thirteenth,
        roles=frozenset(),
        funds=frozenset({"enfea_salute", "bilateralita_confapi"}),
    )


@pytest.mark.parametrize(
    ("month", "thirteenth", "amounts"),
    [
        pytest.param(9, False, ["20.65"], id="month"),
        pytest.param(12, True, [], id="thirteenth"),
    ],
)
def test_the_union_dues(month: int, *, thirteenth: bool, amounts: list[str]) -> None:
    """1% of 2,065.18, on the twelve months alone."""
    result = _run(month=month, dues=date(2026, 1, 1), thirteenth=thirteenth)
    dues = [
        str(e.amount)
        for e in result.ledger_entries
        if e.source_item_id.startswith("union_dues_")
    ]

    assert dues == amounts


@pytest.mark.parametrize(
    ("over_month", "over_two", "amount"),
    [(False, False, "29.15"), (True, False, "19.44"), (True, True, "9.72")],
    ids=["first-month", "second-month", "third-month"],
)
def test_the_mission_share_is_taken_before_rounding(
    *, over_month: bool, over_two: bool, amount: str
) -> None:
    """Art. 47 p. 73: 30%, 20%, 10% of 2,105.47 x 7.8 / 169."""
    event = TravelAllowanceEvent(
        _DAY,
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        mission_over_month=over_month,
        mission_over_two_months=over_two,
    )
    (found,) = (d for d in _run(event).decisions if d.capability == "travel_allowance")

    assert found.inputs["daily_amount"] == Decimal(amount)


def test_a_fine_stops_at_three_hours() -> None:
    """A fine of forty euro takes 37.38 off the net."""
    result = _run(DisciplinaryFineEvent(_DAY, Decimal(40)))
    (fine,) = (d for d in result.decisions if d.capability == "disciplinary_fine")

    assert fine.amount == Decimal("37.38")
    assert _run().period_net - result.period_net == Decimal("37.38")


@pytest.mark.parametrize(
    ("kind", "hours", "week"),
    [
        pytest.param(StudyPermitKind.RIGHT_TO_STUDY, 150, 39, id="right-to-study"),
        pytest.param(StudyPermitKind.RIGHT_TO_STUDY, 150, 20, id="part-time-the-same"),
        pytest.param(StudyPermitKind.EXAM_PREPARATION, 39, 39, id="student"),
        pytest.param(StudyPermitKind.EXAM_PREPARATION, 20, 20, id="part-time-student"),
    ],
)
def test_the_study_permits_keep_the_month_whole(
    kind: StudyPermitKind, hours: int, week: int
) -> None:
    """The hours of the clause are paid, one more is refused."""
    taken = StudyPermitEvent(_DAY, kind, Decimal(hours))
    over = StudyPermitEvent(_DAY, kind, Decimal(hours), hours_taken_before=Decimal(1))

    assert _run(taken, hours=week).period_gross == _run(hours=week).period_gross
    with pytest.raises(
        InvalidInputError, match=rf"{hours - 1}[.0]* left of the {hours}"
    ):
        _run(over, hours=week)
