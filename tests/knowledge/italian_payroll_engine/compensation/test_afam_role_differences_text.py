"""AFAM pay the employer states for a role, and pay recovered or restored."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    SeniorityFact,
    SenioritySource,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("afam-aran")


def _march(
    level: str, *events: WorkEvent, element: IndividualElement | None = None
) -> PeriodResult:
    """Calculate March 2026 for a worker hired on 1 January.

    Returns:
        The regular payroll with the stated events and element.
    """
    return commercio_run(
        *events,
        ccnl_id="afam-aran",
        level_code=level,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        individual_elements=() if element is None else (element,),
    )


@pytest.mark.parametrize(
    ("level", "code", "monthly"),
    [
        ("ELEVATA_QUALIFICAZIONE", "acting_director_difference", "819.83"),
        ("DOCENTE_PRIMA_FASCIA", "direction_function_allowance", "250.00"),
    ],
    ids=["acting-director", "teacher-director"],
)
def test_role_difference_stated_by_the_employer(
    level: str, code: str, monthly: str
) -> None:
    """The difference is added to the month and not to the thirteenth.

    - Acting administrative director, 2005 art. 40 c. 2 p. 29: "la differenza
      tra la propria indennità di amministrazione e quella del direttore";
      2024 art. 159 c. 6 puts the position pay in its place.  A director at
      EUR 15,000 and a deputy at EUR 5,162.03 a year: 9,837.97 / 12 = 819.83.
    - Teacher who directs, 2005 art. 21 c. 5 p. 20: "continua a percepire
      l'indennità di funzione", here EUR 3,000 a year, 250 a month.
    """
    element = IndividualElement(code, Decimal(monthly), extra_months=False)
    paid = _march(level, element=element)
    assert amounts(paid, f"allowance_{code}") == [Decimal(monthly)]
    assert gross_before_public_tfr(paid) - gross_before_public_tfr(
        _march(level)
    ) == Decimal(monthly)


def test_restored_grade_takes_the_band_of_the_whole_service() -> None:
    """2005 art. 45 c. 2 p. 32: the pay "in caso di permanenza nella qualifica".

    A functionary returned to the assistants after twelve years is paid the
    9-14 band of the assistants, EUR 22,386.41 / 12 = 1,865.53 in 2026
    (2025-2027 Table D2 p. 32), and the CIA of 126.98: 1,992.51.
    """
    since = date(2014, 1, 1)
    result = commercio_run(
        ccnl_id="afam-aran",
        level_code="ASSISTENTE",
        employment_period=EmploymentPeriod(since),
        seniority=SeniorityFact.since(since, SenioritySource.EMPLOYER_RECORDS),
    )
    assert gross_before_public_tfr(result) == Decimal("1992.51")


def test_final_sanction_recovers_the_hold_day_paid_in_february() -> None:
    """2024 art. 26 c. 2 p. 40: the hold "deve essere computato nella sanzione".

    Operator, EUR 1,639.73 in March.  Of the two sanctioned days one was
    paid in February during the hold, EUR 90, and one falls in March, six
    hours at EUR 15: 1,639.73 - 90 - 90 = 1,459.73.
    """
    result = _march(
        "OPERATORE",
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal(90),
            reference_period=PeriodId(2026, 2),
            recover_overpayment=True,
        ),
        AbsenceEvent(
            date(2026, 3, 11),
            Decimal(6),
            hourly_rate=Decimal(15),
            suspends_accrual=True,
            no_pay_due=True,
            reason="disciplinary_suspension",
        ),
    )
    assert result.unpaid_absence_deduction == 90
    assert gross_before_public_tfr(result, paid=True) == Decimal("1459.73")
