"""Telecomunicazioni: paid permits, unpaid hours and the disciplinary fine.

Coordinated text of the CCNL of 11 November 2025: marriage "un permesso di
quindici giorni consecutivi" (art. 32 c. 5, PDF p. 88); study "per un massimo di
150 ore pro-capite per triennio" (art. 33 c. 2, p. 91); exams "i due giorni
lavorativi, precedenti la sessione di esami" and, at the university, "ulteriori
nove giorni lavorativi complessivi in ragione d'anno civile" (art. 34 cc. 3-4, p.
92); a month of unpaid leave "non è computabile nell'anzianità di servizio" (art. 34
c. 13, p. 93; also art. 32 c. 14, p. 89, and art. 39 c. 8, p. 101); the permits of
L. 104/1992 count for the TFR (art. 39 c. 1, p. 101).

Level C1: a day off without pay takes 1,988.73 / 26 = 76.49.  A fine is "non
superiore a tre ore della retribuzione base" (art. 46, p. 111): three hours of
1,948.73 over 173, 33.79.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.events import (
    AbsenceEvent,
    DisabilityPermitEvent,
    DisciplinaryFineEvent,
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    InsuredPermitKind,
    LeaveHours,
    ParentalLeaveTaken,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    WeeklyHours,
    WorkerCategory,
    WorkPattern,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_DAY = date(2026, 3, 5)


@pytest.mark.parametrize(
    ("kind", "hours"),
    [
        (StudyPermitKind.RIGHT_TO_STUDY, 8),
        (StudyPermitKind.UNIVERSITY_EXAM, 8),
        (StudyPermitKind.EXAM_PREPARATION, 16),
    ],
)
def test_study_hours_are_paid_in_the_month(kind: StudyPermitKind, hours: int) -> None:
    """Nothing is taken off."""
    event = StudyPermitEvent(_DAY, kind, Decimal(hours))

    assert events_pay(run_tlc(events=(event,))) == []


@pytest.mark.parametrize(
    ("kind", "taken"),
    [(StudyPermitKind.RIGHT_TO_STUDY, 148), (StudyPermitKind.UNIVERSITY_EXAM, 70)],
)
def test_hours_past_the_limit_are_refused(kind: StudyPermitKind, taken: int) -> None:
    """Eight hours with two left of the 150 and of the 72 (nine days)."""
    event = StudyPermitEvent(_DAY, kind, Decimal(8), hours_taken_before=Decimal(taken))
    with pytest.raises(InvalidInputError, match="8 hours"):
        run_tlc(events=(event,))


def test_certified_course_hours_and_repeated_exam() -> None:
    """Arts. 33 cc. 2, 4, 7 p. 91 and 34 c. 5 p. 92: the caller clears eligibility.

    Eight paid hours for a certified 16-hour course within the pool, or for
    a permitted exam day, retain C1 pay of EUR 1988.73. A full day of unpaid
    leave for a further repeat costs EUR 1988.73 / 26 = EUR 76.49.
    """
    for kind in (StudyPermitKind.RIGHT_TO_STUDY, StudyPermitKind.UNIVERSITY_EXAM):
        paid = run_tlc(events=(StudyPermitEvent(_DAY, kind, Decimal(8)),))
        assert paid.paid_gross == Decimal("1988.73")
    unpaid = run_tlc(events=(AbsenceEvent(_DAY, Decimal(8)),))
    assert unpaid.paid_gross == Decimal("1912.24")


def test_approved_unpaid_sickness_extension() -> None:
    """Art. 36 c. 15 pp. 96-97: approved unpaid suspension up to 18 months.

    A full March takes off EUR 1988.73, accrues no leave or TFR and is not
    processed as sickness. The caller has already checked the one-time grant.
    """
    extension = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(173),
        end_date=date(2026, 3, 31),
        working_days=26,
        reason="sickness_unpaid_extension",
    )
    result = run_tlc(events=(extension,))
    assert result.unpaid_absence_deduction == Decimal("1988.73")
    assert result.paid_gross == 0
    assert all(balance.accrued_twelfths == 0 for balance in result.leave_balances)
    assert Decimal(cents(result, "tfr")["tfr"]) == 0
    assert not any(d.capability == "sickness" for d in result.decisions)


_HALF = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}
_TWO_AND_A_HALF_DAYS = WorkPattern(
    tuple(Decimal(hours) for hours in (8, 8, 4, 0, 0, 0, 0))
)


@pytest.mark.parametrize(
    ("pattern", "granted"),
    [
        (None, 8),  # two days of four hours
        (_TWO_AND_A_HALF_DAYS, 16),  # two days of eight hours
    ],
    ids=["horizontal", "vertical"],
)
def test_the_exam_days_of_a_part_timer(
    pattern: WorkPattern | None, granted: int
) -> None:
    """Art. 34 c. 3, 20 hours of 40: "i due giorni lavorativi" are the worker's own."""
    facts = _HALF if pattern is None else {**_HALF, "work_pattern": pattern}
    kind = StudyPermitKind.EXAM_PREPARATION

    within = StudyPermitEvent(_DAY, kind, Decimal(granted))
    assert events_pay(run_tlc(events=(within,), employment=facts)) == []
    past = StudyPermitEvent(_DAY, kind, Decimal(granted + 1))
    with pytest.raises(InvalidInputError, match=f"{granted + 1} hours"):
        run_tlc(events=(past,), employment=facts)


def test_the_marriage_leave_is_paid_whole() -> None:
    """Fifteen days from 2 March."""
    days = tuple(date(2026, 3, 2) + timedelta(n) for n in range(15))
    event = DisabilityPermitEvent(days=days, kind=InsuredPermitKind.MARRIAGE)

    assert events_pay(run_tlc(events=(event,))) == []


def _marriage(
    first: date, until: date | None, category: WorkerCategory
) -> dict[str, str]:
    """Return the items of fifteen days of leave of a worker hired in January.

    Returns:
        The amounts by the suffix of the item, in March 2026.
    """
    days = tuple(first + timedelta(n) for n in range(15))
    period = EmploymentPeriod(date(2026, 1, 1), probation_until=until)
    result = run_tlc(
        events=(DisabilityPermitEvent(days=days, kind=InsuredPermitKind.MARRIAGE),),
        period=period,
        employment={"category": category},
        employer={"inps_sector": TaxSector.INDUSTRIA},
    )
    return {
        i.item_id.rsplit("_", 1)[-1]: str(i.amount)
        for i in result.pay_items
        if "_evt" in i.item_id
    }


@pytest.mark.parametrize(
    ("first", "until", "found"),
    [
        # 13 of 26 payable days of 1,988.73; INPS owes seven.
        (date(2026, 3, 2), date(2026, 3, 2), {"unpaid": "994.37", "inps": "535.43"}),
        (date(2026, 3, 2), date(2026, 3, 1), {"abs": "535.43", "inps": "535.43"}),
        # From 23 March, eight of them in the month.
        (date(2026, 3, 23), date(2026, 3, 31), {"unpaid": "611.92", "inps": "535.43"}),
    ],
    ids=["last-day-of-probation", "day-after", "into-april"],
)
def test_an_operaio_in_probation_keeps_what_inps_owes(
    first: date, until: date, found: dict[str, str]
) -> None:
    """Art. 32 c. 5 (p. 88): "al lavoratore non in prova"; INPS msg. 2951/2023."""
    assert _marriage(first, until, WorkerCategory.OPERAIO) == found


@pytest.mark.parametrize("category", [WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO])
def test_a_clerk_or_quadro_in_probation_has_no_contract_pay(
    category: WorkerCategory,
) -> None:
    """Art. 32 c. 5 (p. 88), 'non in prova': 1,988.73 x 13 / 26 = 994.37 lost."""
    first = date(2026, 3, 2)

    assert _marriage(first, first, category) == {"unpaid": "994.37"}
    assert _marriage(first, first - timedelta(1), category) == {}


def test_a_probation_not_stated_is_asked() -> None:
    """Art. 32 c. 5 (p. 88): hired on 1 January 2026, on leave from 2 March."""
    days = tuple(date(2026, 3, 2) + timedelta(n) for n in range(15))
    result = run_tlc(
        events=(DisabilityPermitEvent(days=days, kind=InsuredPermitKind.MARRIAGE),),
        hired=date(2026, 1, 1),
        employment={"category": WorkerCategory.OPERAIO},
    )
    (issue,) = [
        i for i in result.issues if i.code == "marriage_leave_probation_unknown"
    ]
    assert not issue.blocks
    assert events_pay(result) == ["535.43", "535.43"]


def test_three_days_of_law_104() -> None:
    """Three days of 76.49 taken off and paid by INPS, the TFR on the whole month.

    1,988.73 / 13.5 = 147.31, less 0.50% of the 1,759 that bear contributions, 8.80.
    """
    event = DisabilityPermitEvent(days=tuple(date(2026, 3, d) for d in (2, 3, 4)))
    result = run_tlc(events=(event,))

    assert events_pay(result) == ["229.47", "229.47"]
    assert cents(result, "tfr") == {"tfr": "138.51"}


def test_a_day_without_pay() -> None:
    """Art. 34 c. 7, p. 92, and art. 32 c. 2, p. 87: the pay is not due."""
    event = AbsenceEvent(event_date=_DAY, hours=Decimal(8))

    assert events_pay(run_tlc(events=(event,))) == ["76.49"]


def test_a_month_of_unpaid_leave_accrues_nothing() -> None:
    """March without pay: 1,988.73 taken off and no ferie."""
    event = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(173),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True,
    )
    result = run_tlc(events=(event,))

    assert result.unpaid_absence_deduction == Decimal("1988.73")
    (ferie,) = [b for b in result.leave_balances if b.bucket.value == "ferie"]
    assert ferie.accrued_twelfths == Decimal(0)


@pytest.mark.parametrize(("fine", "taken"), [("33.00", "33.00"), ("34.00", "33.79")])
def test_a_fine_takes_three_hours_at_most(fine: str, taken: str) -> None:
    """A higher fine is cut to the limit."""
    event = DisciplinaryFineEvent(_DAY, Decimal(fine))

    assert cents(run_tlc(events=(event,)), "disciplinary_fine") == {
        "disciplinary_fine": taken
    }


def test_parental_leave_by_the_hour() -> None:
    """Art. 38 c. 8, p. 100, half of the day twice: 91.96 taken off, 30% from INPS.

    INPS day: 3,000.00 / 30 x 13 / 12 = 108.33, 30% of it 32.50.
    """
    event = HourlyParentalLeaveEvent(
        tuple(LeaveHours(date(2026, 3, d), Decimal(4)) for d in (3, 4)),
        date(2020, 1, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(3000), Decimal(0)),
        local_hourly_agreement=False,
    )

    assert events_pay(run_tlc(events=(event,))) == ["91.96", "32.50"]
