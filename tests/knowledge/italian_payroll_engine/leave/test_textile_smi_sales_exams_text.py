"""Annex B art. 7, signed 2022 PDF p. 205: sales representatives' exams.

One paid eight-hour day per university exam, four (32 hours) for a university
 diploma or degree. The VP1 March 2027 national salary is EUR 2,156.91;
 32 normal hours represent EUR 398.97 (2,156.91 x 32 / 173, rounded).
 This is retained monthly salary, not an additional EUR 398.97 bonus.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import Permanent, WorkerCategory
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _sales(*, role: bool = True) -> Employment:
    return Employment(
        ccnl_id="tessile-smi",
        level_code="VP1",
        category=WorkerCategory.IMPIEGATO,
        contract_type=Permanent(),
        roles=frozenset({"sales_rep"}) if role else frozenset(),
        seniority=new_hire(2027),
        tfr_fund=no_tfr_fund(2027),
        tfr_treasury_fund=False,
    )


@pytest.mark.parametrize(
    ("kind", "hours"),
    [(StudyPermitKind.UNIVERSITY_EXAM, 8), (StudyPermitKind.GRADUATION_EXAM, 32)],
)
def test_sales_exam_keeps_normal_pay(kind: StudyPermitKind, hours: int) -> None:
    """The paid exam days leave the EUR 2,156.91 monthly wage intact."""
    result = regular_period(
        employment=_sales(),
        year=2027,
        month=3,
        events=(StudyPermitEvent(date(2027, 3, 10), kind, Decimal(hours)),),
    )
    assert result.period_gross == Decimal("2156.91")
    assert not any(item.kind == "absence_deduction" for item in result.pay_items)


def test_four_days_preserve_the_hand_calculated_hourly_wage() -> None:
    """Four days retain EUR 2,156.91 x 32/173 = EUR 398.97 of VP1 pay."""
    unpaid = regular_period(
        employment=_sales(),
        year=2027,
        month=3,
        events=(
            AbsenceEvent(
                date(2027, 3, 10),
                Decimal(32),
                hourly_rate=Decimal("2156.91") / Decimal(173),
                no_pay_due=False,
            ),
        ),
    )
    assert [
        item.amount for item in unpaid.pay_items if item.kind == "absence_deduction"
    ] == [Decimal("398.97")]


@pytest.mark.parametrize(
    ("kind", "hours", "role", "prior"),
    [
        (StudyPermitKind.UNIVERSITY_EXAM, 9, True, 0),
        (StudyPermitKind.GRADUATION_EXAM, 33, True, 0),
        (StudyPermitKind.GRADUATION_EXAM, 32, False, 0),
        (StudyPermitKind.GRADUATION_EXAM, 32, True, 8),
    ],
)
def test_excess_and_wrong_exam_inputs_are_refused(
    kind: StudyPermitKind, hours: int, role: bool, prior: int
) -> None:
    """One event represents one exam, not an annual pool of exam days."""
    with pytest.raises(InvalidInputError):
        regular_period(
            employment=_sales(role=role),
            year=2027,
            month=3,
            events=(
                StudyPermitEvent(
                    date(2027, 3, 10), kind, Decimal(hours), Decimal(prior)
                ),
            ),
        )
