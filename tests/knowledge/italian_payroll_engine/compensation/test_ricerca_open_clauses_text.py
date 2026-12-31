"""Research bodies: 1996 art. 47 p. 81; 2002 arts. 51/61 pp. 49/58.

The body states the overtime rate and hence the shift supplement: at EUR 10
per hour, eight hours earn 8 * 10 * 20%, 50% or 80%, respectively.
The teaching rates are EUR 25.82 and EUR 51.65 per hour (2017
collection pp. 116-117); the body may change them. The 2006 art. 6
(collection pp. 39-40) preserves a transfer excess as absorbable pay.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.employment.period.causes.types import TerminationCause
from italian_payroll_engine.events import (
    BonusEvent,
    DisabilityPermitEvent,
    GenderViolenceLeaveEvent,
    ShiftKind,
    ShiftWorkEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.run.models import PayrollRun, RunKind
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("enti-ricerca-aran")
_ID = "enti-ricerca-aran"


def _run(*events: WorkEvent, **worker: object) -> PeriodResult:
    return commercio_run(
        *events,
        ccnl_id=_ID,
        level_code="VI",
        category=WorkerCategory.IMPIEGATO,
        **worker,  # type: ignore[arg-type]
    )


def _gross(*events: WorkEvent, **worker: object) -> Decimal:
    return _run(*events, **worker).period_gross


@pytest.mark.parametrize(
    ("kind", "day", "amount"),
    [
        (ShiftKind.DAY, date(2026, 3, 10), "16.00"),
        (ShiftKind.DAY, date(2026, 3, 15), "40.00"),
        (ShiftKind.NIGHT, date(2026, 3, 15), "64.00"),
    ],
)
def test_shift_supplement_from_body_overtime_rate(
    kind: ShiftKind, day: date, amount: str
) -> None:
    """Art. 47(2-3), p. 81: eight hours at EUR 10 times 20/50/80 percent.

    Night is 22:00 to 06:00, with at most ten monthly night shifts.
    The body supplies the actual overtime rate and resulting supplement.
    """
    event = ShiftWorkEvent(
        day, hours=Decimal(8), kind=kind, supplement_amount=Decimal(amount)
    )
    assert _gross(event) - _gross() == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "rate", "expected"),
    [(2, "25.82", "51.64"), (5, "10.328", "51.64"), (2, "51.65", "103.30")],
)
def test_body_funded_teaching(hours: int, rate: str, expected: str) -> None:
    """Arts. 51(13), 61(8), pp. 49/58: 40% during duty (25.82 * .4).

    Two hours outside duty earn 2 * 25.82 for staff or 2 * 51.65
    for researchers. Employer changes to these rates are caller facts.
    """
    event = BonusEvent(date(2026, 3, 10), Decimal(hours) * Decimal(rate), kind="bonus")
    assert _gross(event) - _gross() == Decimal(expected)


def test_transfer_excess_as_individual_element() -> None:
    """2006 art. 6(3), collection pp. 39-40: EUR 100 excess is preserved.

    The employer establishes the source wage and corresponding excess.
    """
    excess = IndividualElement(
        "transfer_excess", Decimal(100), absorbable=True, as_of=date(2026, 1, 1)
    )
    assert _gross(individual_elements=(excess,)) - _gross() == Decimal(100)


def test_probation_exit_settles_thirteenth() -> None:
    """2024 art. 124(9), p. 149: one March month accrues 2170.13 / 12.

    Leaving at the end of the first probation month earns EUR 180.84.
    """
    result = _run(
        run=PayrollRun(RunKind.TERMINATION, 3, 2026),
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
        ),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("extra_month_thirteenth_")
        ),
        Decimal(0),
    ) == Decimal("180.84")


@pytest.mark.parametrize(
    "event",
    [
        DisabilityPermitEvent((date(2026, 3, 10),)),
        GenderViolenceLeaveEvent((date(2026, 3, 10),)),
    ],
)
def test_protected_leave_counts_in_thirteenth(event: WorkEvent) -> None:
    """2024 arts. 129(1) p. 153 and 17(4) p. 28: 2170.13 / 12."""
    result = _run(
        event,
        run=PayrollRun(RunKind.TERMINATION, 3, 2026),
        employment_period=EmploymentPeriod(
            date(2026, 3, 1),
            date(2026, 3, 31),
            ended_by=TerminationCause.RESIGNATION,
        ),
    )
    assert sum(
        (
            item.amount
            for item in result.pay_items
            if item.item_id.startswith("extra_month_thirteenth_")
        ),
        Decimal(0),
    ) == Decimal("180.84")


def test_transfer_starts_with_new_grade_salary() -> None:
    """2006 art. 6(1-3), pp. 39-40: VI salary EUR 2170.13 plus excess."""
    assert _gross() == Decimal("2170.13")


def test_disability_permit_preserves_monthly_pay() -> None:
    """2024 art. 129(1), p. 153: paid permit keeps salary and thirteenth."""
    event = DisabilityPermitEvent((date(2026, 3, 10),))
    assert _run(event).period_net == _run().period_net


def test_violence_leave_preserves_monthly_pay() -> None:
    """2024 art. 17(3-4), p. 28: protected leave counts for thirteenth."""
    event = GenderViolenceLeaveEvent((date(2026, 3, 10),))
    assert _run(event).period_net == _run().period_net
