"""Servizi ambientali, art. 71 (p. 177) and Appendix A (pp. 186-187): the TFR base.

C. 2 lists the elements and c. 3 makes the list "tassativa": base, seniority
"con esclusione dell'importo maturato fino a concorrenza del valore dei primi
3,5 aumenti periodici", merit, ad personam, 14th, the quadri allowance, night
pay when at least half of the days worked are nights, snow.  Nota a verbale: "la
tredicesima mensilità è esclusa [...] a far data dall'1-01-1998".  The EDR of
10.33 stays in, a declared reading.

Staff in service on 30 April 2008 (Appendix A): every step, and also the pay for
a holiday on a Sunday (12), Easter (10), the notice (13), shift (18), festive
(19, 21) and Sunday work (20).

By hand at C1 in May 2026, 2148.77 and a step of 20.92 (3.5 are 73.22):

- hired 1 January 2014, 120/36 of a step, 69.73: all out, 2159.10;
- hired 1 June 2013, 127/36, 73.80: 0.58 stays, 2159.68;
- hired 1 January 2010, 168/36, 97.63: 24.41 stay, 2183.51;
- hired 1 May 2008, 188/36, 109.25: 36.03 stay, 2195.13;
- hired 30 April 2008, the same 109.25, all in: 2268.35.

A year of the worker of 2014: 2059.93 in January and 11 x 2148.77, 12 x 10.33
and the whole 14th of 2218.50 (2148.77 + 69.73): 28038.86.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Headcount,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    NoticeIndemnityEvent,
    OvertimeEvent,
    ShiftKind,
    ShiftWorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    PeriodState,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.igiene_cases import (
    HIRED_2014,
    payslip,
    worker,
)
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, ENGINE

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("igiene-ambientale-utilitalia")

_BEFORE = date(2008, 4, 30)
_DAY = date(2026, 5, 12)


def _base(result: PeriodResult) -> Decimal:
    """Return the TFR base of a payslip.

    Returns:
        The amount divided by 13.5.
    """
    (decision,) = [d for d in result.decisions if d.capability == "tfr"]
    base = decision.inputs["base"]
    assert isinstance(base, Decimal)
    return base


def _extra_month(run: PayrollRun, month: int, hired: date) -> Decimal:
    return _base(
        ENGINE.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, month, 20),
                employment=worker(hired=hired),
                employer=EMPLOYER,
                facts=PeriodFacts(),
                opening_state=PeriodState.zero(),
            )
        )
    )


@pytest.mark.parametrize(
    ("hired", "base"),
    [
        (HIRED_2014, "2159.10"),
        (date(2013, 7, 1), "2159.10"),
        (date(2013, 6, 1), "2159.68"),
        (date(2010, 1, 1), "2183.51"),
        (date(2008, 5, 1), "2195.13"),
        (_BEFORE, "2268.35"),
    ],
    ids=["below", "exactly_3.5", "above", "two_thirds_more", "first_day", "in_service"],
)
def test_the_steps_of_a_month(hired: date, base: str) -> None:
    """Art. 71 c. 2: only the seniority above 3.5 steps; App. A: all of it."""
    assert _base(payslip(5, worker(hired=hired))) == Decimal(base)


@pytest.mark.parametrize(
    ("firm", "base"),
    [("ordinary_regime", "2268.35"), ("assoambiente_2016_regime", "2195.13")],
)
def test_the_staff_of_2008_by_firm(firm: str, base: str) -> None:
    """P. 178: the special rule is "per le aziende" of the CCNL of 10 July 2016.

    Appendix B, for those of 6 December 2016, has none on art. 71: there the staff
    of 30 April 2008 has the closed list of c. 2, 36.03 of the 109.25 of steps.
    """
    employer = EmployerProfile(headcount=Headcount(80), subsector=firm)
    assert _base(payslip(5, worker(hired=_BEFORE), employer=employer)) == Decimal(base)


@pytest.mark.parametrize(
    ("run", "month", "hired", "base"),
    [
        (PayrollRun.thirteenth(2026, 12), 12, HIRED_2014, "0"),
        (PayrollRun.thirteenth(2026, 12), 12, _BEFORE, "0"),
        (PayrollRun.fourteenth(2026, 6), 6, HIRED_2014, "2218.50"),
        (PayrollRun.fourteenth(2026, 6), 6, _BEFORE, "2258.02"),
    ],
    ids=["thirteenth", "thirteenth_before", "fourteenth", "fourteenth_before"],
)
def test_the_extra_months(run: PayrollRun, month: int, hired: date, base: str) -> None:
    """Nota a verbale and c. 2: no 13th, the 14th whole with its steps."""
    assert _extra_month(run, month, hired) == Decimal(base)


def test_a_year() -> None:
    """28,038.86 in 2026, against 31,879.75 of all the pay."""
    months = sum((_base(payslip(month)) for month in range(1, 13)), Decimal(0))
    fourteenth = _extra_month(PayrollRun.fourteenth(2026, 6), 6, HIRED_2014)
    assert months + fourteenth == Decimal("28038.86")


@pytest.mark.parametrize(
    ("event", "new", "before"),
    [
        (OvertimeEvent(_DAY, Decimal(10)), "0", "0"),
        (NightShiftEvent(_DAY, hours=Decimal(8), regular=True), "34.66", "35.27"),
        (NightShiftEvent(_DAY, hours=Decimal(8), regular=False), "0", "0"),
        (
            HolidayWorkEvent(_DAY, hours=Decimal(7), kind=HolidayWorkKind.HOLIDAY),
            "0",
            "140.29",
        ),
        (
            HolidayWorkEvent(
                _DAY, hours=Decimal(7), kind=HolidayWorkKind.SUNDAY, shifts=1
            ),
            "0",
            "7.00",
        ),
        (
            ShiftWorkEvent(
                _DAY, kind=ShiftKind.DAY, shifts=10, service="rotating_three_shifts"
            ),
            "0",
            "35.65",
        ),
        (AbsenceEvent(_DAY, Decimal(8)), "-82.65", "-86.85"),
    ],
    ids=[
        "overtime",
        "half_the_nights",
        "few_nights",
        "festive",
        "sunday",
        "shift",
        "unpaid",
    ],
)
def test_what_an_event_adds(event: WorkEvent, new: str, before: str) -> None:
    """Art. 71 c. 2 and App. A points 7, 18, 19 and 20.

    8 nights hours x 33% of 2218.50 / 169, or of 2258.02 / 169: 34.66, 35.27.
    7 festive hours at 150% of 2258.02 / 169: 46.76 + 93.53.  A day off without
    pay, 2218.50 / 26 = 85.33, takes off only the base: 2148.77 / 26 = 82.65.
    """
    for hired, added in ((HIRED_2014, new), (_BEFORE, before)):
        plain, paid = (
            _base(payslip(5, worker(hired=hired), *events)) for events in ((), (event,))
        )
        assert paid - plain == Decimal(added)


@pytest.mark.parametrize("month", [4, 11], ids=["easter", "all_saints"])
@pytest.mark.parametrize(
    ("hired", "base"),
    [(HIRED_2014, "2159.10"), (_BEFORE, "2355.59")],
    ids=["new", "before"],
)
def test_a_holiday_on_a_sunday(month: int, hired: date, base: str) -> None:
    """App. A points 10 and 12: 2268.35 / 26 = 87.24 for the staff of 2008 alone."""
    assert _base(payslip(month, worker(hired=hired))) == Decimal(base)


def test_what_is_agreed_with_the_worker() -> None:
    """Art. 71 c. 2: merit, superminimo and ad personam are in the list."""
    merit = IndividualElement("superminimo", Decimal(100), absorbable=False)
    paid = payslip(5, worker(individual_elements=(merit,)))
    assert _base(paid) == Decimal("2259.10")


@pytest.mark.parametrize(
    ("hired", "base"),
    [(HIRED_2014, "4192.73"), (_BEFORE, "9629.31")],
    ids=["new", "before"],
)
def test_the_last_payslip(hired: date, base: str) -> None:
    """Eleven twelfths of the 14th, no 13th; the notice only for the staff of 2008.

    2159.10 + 2218.50 x 11/12 = 2033.63; 2268.35 + 2258.02 x 11/12 = 2069.86 and
    the 60 days of notice, 5291.10: two months of 2268.35 with a twelfth of the
    13th (2268.35) and of the 14th (2258.02).
    """
    ended = date(2026, 5, 31)
    left = worker(
        hired=hired,
        employment_period=EmploymentPeriod(
            hired, ended, ended_by=TerminationCause.DISMISSAL, just_cause=False
        ),
    )
    employer = EmployerProfile(headcount=Headcount(80), subsector="ordinary_regime")
    result = payslip(5, left, NoticeIndemnityEvent(ended), employer=employer)
    assert _base(result) == Decimal(base)


def test_a_hire_date_not_stated() -> None:
    """P. 178: the two lists differ, so the run says which date it needs."""
    unknown = worker(employment_period=None, seniority=None)
    issues = {i.code: i.capability for i in payslip(5, unknown).issues}
    assert issues["hire_cohort_unknown"] == "tfr"
