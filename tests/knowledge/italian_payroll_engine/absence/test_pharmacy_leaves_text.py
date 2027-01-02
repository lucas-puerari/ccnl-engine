"""Private pharmacies, leaves, suspensions, fines and the union dues.

CCNL of 7 September 2021, arts. 33-39 (PDF pp. 18-19), 84-94 (pp. 30-32).  Level 4 with
one increment: 1,563.40 a month in an urban pharmacy and 1,522.71 in a subsidised
rural one; a day is 1/26 (art. 57, p. 24), 60.13 and 58.57.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisciplinaryFineEvent,
    MaternityLeaveEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from tests.knowledge.italian_payroll_engine.builders_pharmacy import (
    BOTH,
    RURAL,
    STEPPED,
    URBAN,
    both,
    pharmacist,
    pharmacy_run,
    total,
)

_EACH = pytest.mark.parametrize(
    "ccnl", [pytest.param(URBAN, marks=BOTH[0]), pytest.param(RURAL, marks=BOTH[1])]
)


def _away(reason: str, last: int, hours: int) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 3, 2), Decimal(hours), end_date=date(2026, 3, last), reason=reason
    )


@_EACH
@pytest.mark.parametrize(
    ("reason", "last", "hours"),
    [
        ("marriage_leave", 16, 88),
        ("bereavement_leave", 5, 32),
        ("union_leave", 2, 8),
        ("employer_suspension", 6, 40),
    ],
)
def test_a_paid_leave_takes_nothing_off(
    ccnl: str, reason: str, last: int, hours: int
) -> None:
    """Art. 34, 15 days; art. 35, 4 days; arts. 90 and 93; art. 38.

    "decorre la normale retribuzione"; "permesso retribuito"; "permessi retribuiti";
    "ha diritto all'ordinaria retribuzione per tutto il periodo della sospensione".
    """
    worker = pharmacist(ccnl, hired=STEPPED)
    result = pharmacy_run(worker, 3, _away(reason, last, hours))

    assert result.unpaid_absence_deduction == 0


@both("1563.40", "1522.71")
@pytest.mark.parametrize("reason", ["personal_leave", "criminal_proceeding"])
def test_an_unpaid_leave_takes_the_month(
    ccnl: str, amount: Decimal, reason: str
) -> None:
    """Art. 39: "non retribuita e senza decorso dell'anzianità"; art. 88 alike."""
    event = replace(_away(reason, 31, 176), event_date=date(2026, 3, 1))
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 3, event)

    assert result.unpaid_absence_deduction == amount


@_EACH
def test_forty_hours_a_year_to_prepare_the_exams(ccnl: str) -> None:
    """Art. 36: "altri cinque giorni retribuiti (pari a 40 ore lavorative)"."""
    worker = pharmacist(ccnl)
    permit = StudyPermitEvent(
        date(2026, 3, 10), StudyPermitKind.EXAM_PREPARATION, Decimal(40)
    )
    result = pharmacy_run(worker, 3, permit)

    assert result.unpaid_absence_deduction == 0
    with pytest.raises(InvalidInputError):
        pharmacy_run(worker, 3, replace(permit, hours=Decimal(48)))


@pytest.mark.parametrize(
    ("ccnl", "days", "fine"),
    [
        pytest.param(URBAN, "120.26", "12.03", marks=BOTH[0]),
        pytest.param(RURAL, "117.13", "11.71", marks=BOTH[1]),
    ],
    ids=["urban", "rural"],
)
def test_two_days_of_unjustified_absence(ccnl: str, days: str, fine: str) -> None:
    """Art. 33 a: two days of 1/26 and a fine of 10% at most, whatever is asked.

    Declared reading: 10% of the pay of the days lost.
    """
    result = pharmacy_run(
        pharmacist(ccnl, hired=STEPPED),
        3,
        AbsenceEvent(
            date(2026, 3, 3),
            Decimal(16),
            end_date=date(2026, 3, 4),
            reason="unjustified_absence",
        ),
        DisciplinaryFineEvent(
            date(2026, 3, 10), Decimal(20), unjustified_absence=True, absence_days=2
        ),
    )

    assert result.unpaid_absence_deduction == Decimal(days)
    assert total(result, "disciplinary_fine") == Decimal(fine)


@both("36.15", "35.21")
def test_a_fine_has_four_hours_at_most(ccnl: str, amount: Decimal) -> None:
    """Art. 86 n. 3: 50.00 asked, 4 x 1,563.40 / 173 withheld."""
    fine = DisciplinaryFineEvent(date(2026, 3, 10), Decimal(50))
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 3, fine)

    assert total(result, "disciplinary_fine") == amount


@both("8.92", "8.68")
def test_an_hour_late_costs_its_pay_and_an_equal_fine(
    ccnl: str, amount: Decimal
) -> None:
    """Art. 84: the hour, 1,542.75 / 173, "maggiorato di una multa pari"."""
    result = pharmacy_run(
        pharmacist(ccnl),
        3,
        AbsenceEvent(date(2026, 3, 10), Decimal(1)),
        DisciplinaryFineEvent(date(2026, 3, 10), amount),
    )

    assert result.unpaid_absence_deduction == amount
    assert total(result, "disciplinary_fine") == amount


@_EACH
def test_the_dues_of_the_delegation_are_withheld(ccnl: str) -> None:
    """Art. 94: "l'ammontare del contributo da trattenere" is in the delegation."""
    worker = replace(
        pharmacist(ccnl),
        union_dues_amount=Decimal(10),
        union_dues_from=date(2026, 1, 1),
    )
    plain = pharmacy_run(pharmacist(ccnl), 3)
    withheld = pharmacy_run(worker, 3)

    assert plain.period_net - withheld.period_net == Decimal(10)


@both("1507.81", "1468.57")
def test_the_maternity_indemnity_is_advanced(ccnl: str, amount: Decimal) -> None:
    """Art. 50: "anticipate dal datore di lavoro", 80% of INPS and no top-up.

    The daily pay is 1,563.40 / 30 with the twelfths of the 13th and the 14th.
    """
    leave = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31))
    result = pharmacy_run(pharmacist(ccnl, hired=STEPPED), 3, leave)

    assert total(result, "_inps") == amount
