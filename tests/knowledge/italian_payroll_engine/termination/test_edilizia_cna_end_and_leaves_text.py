"""Building crafts: probation, death, late pay, study, dues and trasferta.

CCNL edilizia artigianato, print of 20 May 2025 (PDF 0c6e4b8d8ade...), PDF pages.

- Art. 3 (p. 29): in the probation of an operaio "senza preavviso né diritto ad
  indennità"; art. 46 (p. 83): the impiegato dismissed in the probation is paid to
  the half or to the end of the month;
- arts. 34 and 73 (pp. 61, 98): TFR and notice to the heirs (art. 2122 c.c.);
- arts. 26 and 60 (pp. 55, 90): a late pay gives the right to leave with the notice;
- art. 86 (p. 131): 150 paid hours in three years; art. 76 (p. 99): the dues;
- arts. 52, 58 and 68 (pp. 86, 89, 95): own vehicle, 15% of the expenses, marriage.

Level 5 of the impiegati in 2026: 1,646.04 + 522.91 + 10.33 = 2,179.28 a month.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    StudyPermitEvent,
    StudyPermitKind,
    TravelAllowanceEvent,
)
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.compensation.building_payslips import (
    building_payslip,
)
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("edilizia-artigianato-cna")

_ID, _CLERK = "edilizia-artigianato-cna", WorkerCategory.IMPIEGATO
_FIFTH = f"{_ID} 5 impiegato"
_MONTH = Decimal("2179.28")
_PROBATION = date(2026, 8, 31)


@pytest.mark.parametrize(
    ("cause", "day", "gross"),
    [
        (TerminationCause.DISMISSAL, 10, "1526.53"),
        (TerminationCause.DISMISSAL, 20, "2989.65"),
        (TerminationCause.RESIGNATION, 10, "1224.21"),
    ],
    ids=["first_half", "second_half", "resignation"],
)
def test_the_end_in_the_probation(
    cause: TerminationCause, day: int, gross: str
) -> None:
    """June 2026: 88 hours to the 15th, the month, 64 hours to the 10th.

    1,108.53, 2,179.28 or 806.21, two or three twelfths of the tredicesima (363.21
    or 544.82), the leave not taken and its share of the fund; no premio annuo.
    """
    worker = Leaver(_ID, "5", date(2026, 4, 1), _CLERK)
    result = terminate(worker, date(2026, 6, day), cause, probation_until=_PROBATION)

    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize("cause", [TerminationCause.DISMISSAL, TerminationCause.DEATH])
def test_an_operaio_in_the_probation_has_no_notice(cause: TerminationCause) -> None:
    """Nothing, then the seven working days of art. 33: 1,954.90 / 22 x 7."""
    worker = Leaver(_ID, "3", date(2026, 4, 1), WorkerCategory.OPERAIO)
    on_trial = terminate(worker, date(2026, 6, 10), cause, probation_until=_PROBATION)
    after = terminate(worker, date(2026, 6, 10), cause)

    assert on_trial.period_gross == Decimal(0)
    assert after.period_gross == Decimal("622.01")


@pytest.mark.parametrize(
    ("cause", "just_cause"),
    [(TerminationCause.DEATH, False), (TerminationCause.RESIGNATION, True)],
    ids=["death", "late_pay"],
)
@pytest.mark.parametrize(
    ("level", "category", "notice"),
    [("5", _CLERK, "4286.29"), ("3", WorkerCategory.OPERAIO, "888.59")],
    ids=["impiegato", "operaio"],
)
def test_the_notice_to_the_heirs_and_for_a_late_pay(
    level: str,
    category: WorkerCategory,
    notice: str,
    cause: TerminationCause,
    just_cause: bool,
) -> None:
    """That of a dismissal: a month and a half from 15 June, or ten days.

    Level 5 with two scatti of 12.55: 2,204.38 x 14 / 12 x (1.5 + 5 / 30).
    Level 3: 1,954.90 with the EDR, 10 of 22 working days.
    """
    worker = Leaver(_ID, level, date(2022, 1, 1), category)
    result = terminate(worker, date(2026, 6, 10), cause, just_cause=just_cause)

    assert decision(result, "notice_indemnity_due").amount == Decimal(notice)


def test_the_hours_of_study_are_150() -> None:
    """The hour that makes 150 keeps the pay; one more is refused."""
    kind, day = StudyPermitKind.RIGHT_TO_STUDY, date(2026, 3, 9)
    whole = StudyPermitEvent(day, kind, Decimal(8), Decimal(142))

    assert building_payslip(_FIFTH, events=(whole,)).period_gross == _MONTH
    with pytest.raises(InvalidInputError):
        building_payslip(
            _FIFTH, events=(StudyPermitEvent(day, kind, Decimal(1), Decimal(150)),)
        )


def test_the_hours_of_study_of_a_part_time_are_in_proportion() -> None:
    """Art. 97 (p. 144): half the week, 75 hours; one more is refused."""
    kind, day = StudyPermitKind.RIGHT_TO_STUDY, date(2026, 3, 9)
    whole = StudyPermitEvent(day, kind, Decimal(4), Decimal(71))
    plain = building_payslip(_FIFTH, weekly=20).period_gross

    assert building_payslip(_FIFTH, weekly=20, events=(whole,)).period_gross == plain
    beyond = StudyPermitEvent(day, kind, Decimal(1), Decimal(75))
    with pytest.raises(InvalidInputError):
        building_payslip(_FIFTH, weekly=20, events=(beyond,))


@pytest.mark.parametrize(
    ("overnight", "refunded", "expenses", "amount"),
    [(True, "both", 120, "18.00"), (False, "one", 30, "4.50")],
    ids=["night", "day"],
)
def test_a_trasferta_adds_a_share_of_the_expenses(
    overnight: bool, refunded: Literal["one", "both"], expenses: int, amount: str
) -> None:
    """15% of 120.00 of board and lodging, of 30.00 of board."""
    event = TravelAllowanceEvent(
        date(2026, 3, 10),
        1,
        outside_municipality=True,
        meals_lodging=refunded,
        overnight=overnight,
        documented_expenses=Decimal(expenses),
        hours_away=Decimal(10),
    )
    paid = building_payslip(_FIFTH, events=(event,))

    assert paid.period_gross - _MONTH == Decimal(amount)


def test_the_own_vehicle_is_an_agreed_amount() -> None:
    """Art. 52: "da concordarsi"; 100.00 a month and nothing in the premio annuo."""
    agreed = (
        IndividualElement(
            "own_vehicle", Decimal(100), extra_months=False, tfr_relevant=False
        ),
    )
    run = PayrollRun.fourteenth(2026, 6)

    assert building_payslip(_FIFTH, individual=agreed).period_gross == _MONTH + 100
    assert building_payslip(_FIFTH, 6, run=run, individual=agreed).period_gross == (
        building_payslip(_FIFTH, 6, run=run).period_gross
    )
