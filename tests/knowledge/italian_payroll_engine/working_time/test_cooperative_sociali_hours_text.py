"""Cooperative sociali: overtime, Sunday, part time, absences and their TFR.

CCNL 2023-2025, Legacoopsociali edition (sha256
3ed1d09098959f8b7fb50da86d4f6f1bf3a22023bf1d8852614899ed88919440), PDF pages.
C1, March 2026, one scatto: 1,545.21 + 18.59 = 1,563.80 a month, 9.4776 an hour
over 165 (art. 75, p. 106); the minimo alone is 9.3649.

- Art. 53 (p. 92): the maggiorazioni are "riferite ai minimi contrattuali
  conglobati"; the hour, on which the clause is silent, is the whole pay.  Ten
  hours, 94.78 and 15% 14.05, 30% 28.09 or 50% 46.82.
- Art. 55 (p. 93): 15% of the minimi on a Sunday and on a holiday, eight hours
  11.24.
- Art. 26 (pp. 53-54), a part time of 20 hours: supplementary hours at 27% of
  the "retribuzione oraria globale", 120.37 for ten; hours moved 2% alone,
  1.90; hours added 2%, 96.67.
- Art. 41 (p. 74): an absence loses "la retribuzione corrispondente alla non
  effettuazione delle ore lavorabili": 7.6 hours 72.03, 2 hours 18.96.  A day
  stated as such is the 26th of art. 59 (p. 96): 60.15.
- Art. 59 and 60 (pp. 96-97): a holiday on a Sunday and the 4 November pay a
  26th "in aggiunta alla normale retribuzione": November 2026 has both.
- Art. 35 (p. 69) leaves the TFR to the law: what is not occasional is in.  The
  27% is "comprensiva di tutti gli effetti sugli altri istituti": out.
- Art. 54 (p. 91): 12.39 a night "oltre le quattro ore e fino alle otto", 6.20
  over two hours up to four; for the custody staff who work at night alone, 10%
  of the "paga oraria lorda" of each hour: ten hours 9.48.
- Art. 56 (p. 92): 10% "della quota oraria lorda" of each hour of the rotating
  shift: eight hours 7.58.
- Art. 57 b (p. 93): 20.00 a night in the structure; art. 58 (p. 93): 1.55 an
  hour of pronta disponibilita: 12 hours 18.60, five 7.75, two nights 40.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
    PeriodResult,
)
from italian_payroll_engine.events import (
    AbsenceEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
    ShiftKind,
    ShiftWorkEvent,
    StandbyEvent,
    StandbyKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    IndividualElement,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.termination.builders import tfr_quota

pytestmark = pytest.mark.census("cooperative-sociali")

_ENGINE = PayrollEngine.bundled()
_HIRED = date(2023, 9, 1)
_DAY = date(2026, 3, 10)
_TEN, _EIGHT = Decimal(10), Decimal(8)


def _run(
    *events: WorkEvent,
    month: int = 3,
    part_time: bool = False,
    elements: tuple[IndividualElement, ...] = (),
) -> PeriodResult:
    return _ENGINE.calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="cooperative-sociali",
                level_code="C1",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
                roles=frozenset(),
                full_time_week_days=5,
                individual_elements=elements,
                weekly_hours=WeeklyHours(Decimal(20)) if part_time else None,
                full_time_weekly_hours=WeeklyHours(Decimal(38)) if part_time else None,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
            opening_state=fresh_tax_year(2026),
        )
    )


def _paid(event: WorkEvent, *, part_time: bool = False) -> Decimal:
    worked, alone = _run(event, part_time=part_time), _run(part_time=part_time)
    return worked.period_gross - alone.period_gross


def _absent(
    hours: str,
    last: date = _DAY,
    *,
    first: date = _DAY,
    days: int | None = None,
    reason: str | None = None,
) -> AbsenceEvent:
    return AbsenceEvent(
        first,
        Decimal(hours),
        end_date=last,
        working_days=days,
        reason=reason,
        suspends_accrual=False,
        no_pay_due=False,
    )


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.WEEKDAY, "108.82"),
        (OvertimeKind.NIGHT, "122.87"),
        (OvertimeKind.HOLIDAY, "122.87"),
        (OvertimeKind.NIGHT_HOLIDAY, "141.60"),
    ],
    ids=["day", "night", "festive", "festive-night"],
)
def test_overtime_pays_the_whole_hour_and_a_premium_on_the_minimo(
    kind: OvertimeKind, pay: str
) -> None:
    """Ten hours of the monthly pay and the maggiorazione of the minimo."""
    assert _paid(OvertimeEvent(_DAY, _TEN, kind=kind)) == Decimal(pay)


def test_an_individual_element_is_in_the_hour_alone() -> None:
    """165.00 a month add 1.00 to the hour and nothing to the premium."""
    element = (IndividualElement(code="superminimo", monthly=Decimal(165)),)
    overtime = OvertimeEvent(_DAY, _TEN, kind=OvertimeKind.WEEKDAY)

    paid = (
        _run(overtime, elements=element).period_gross
        - _run(elements=element).period_gross
    )

    assert paid == Decimal("118.82")


@pytest.mark.parametrize("kind", [HolidayWorkKind.SUNDAY, HolidayWorkKind.HOLIDAY])
def test_a_sunday_and_a_holiday_add_15_percent_of_the_minimo(
    kind: HolidayWorkKind,
) -> None:
    """Eight hours within the week."""
    assert _paid(HolidayWorkEvent(_DAY, hours=_EIGHT, kind=kind)) == Decimal("11.24")


@pytest.mark.parametrize(
    ("kind", "pay"),
    [
        (OvertimeKind.SUPPLEMENTARY, "120.37"),
        (OvertimeKind.ELASTIC_PLACEMENT, "1.90"),
        (OvertimeKind.ELASTIC_INCREASE, "96.67"),
    ],
    ids=["supplementary", "moved", "added"],
)
def test_the_hours_of_a_part_time(kind: OvertimeKind, pay: str) -> None:
    """Ten hours, on the hour of the whole pay."""
    assert _paid(OvertimeEvent(_DAY, _TEN, kind=kind), part_time=True) == Decimal(pay)


@pytest.mark.parametrize(
    ("absence", "lost"),
    [
        (_absent("2"), "18.96"),
        (_absent("7.6"), "72.03"),
        (_absent("7.6", days=1), "60.15"),
        (
            _absent("22.8", date(2026, 3, 12), reason="disciplinary_suspension"),
            "216.09",
        ),
    ],
    ids=["delay", "day-in-hours", "day", "suspension"],
)
def test_an_unpaid_absence_loses_its_hours(absence: AbsenceEvent, lost: str) -> None:
    """Hours at 1/165, a stated working day at 1/26."""
    assert _run(absence).unpaid_absence_deduction == Decimal(lost)


@pytest.mark.parametrize(
    ("reason", "gross"),
    [
        (None, "1684.09"),
        ("imputable_to_worker", "1563.80"),
        ("disciplinary_suspension", "1563.80"),
        ("unjustified_absence", "1563.80"),
    ],
)
def test_a_holiday_adds_nothing_in_an_absence_of_the_worker(
    reason: str | None, gross: str
) -> None:
    """1 November, a Sunday, and the 4 November: 60.15 (60.145) each."""
    first, last = date(2026, 11, 1), date(2026, 11, 7)
    absence = _absent("38", last, first=first, reason=reason)

    assert _run(month=11).period_gross == Decimal("1684.09")
    assert _run(absence, month=11).period_gross == Decimal(gross)


def test_regular_work_is_in_the_tfr() -> None:
    """Gross / 13.5 less 0.50%: the pay of the work adds its share."""
    kind, sunday = OvertimeKind.WEEKDAY, HolidayWorkKind.SUNDAY
    regular = OvertimeEvent(_DAY, _TEN, kind=kind, non_occasional=True)
    once = OvertimeEvent(_DAY, _TEN, kind=kind, non_occasional=False)

    assert tfr_quota(_run()) == Decimal("108.02")
    assert tfr_quota(_run(regular)) == Decimal("115.53")
    assert tfr_quota(_run(once)) == Decimal("107.47")
    assert tfr_quota(
        _run(HolidayWorkEvent(_DAY, hours=_EIGHT, kind=sunday, regular=True))
    ) == Decimal("108.79")


def test_the_supplementary_hours_are_out_of_the_tfr() -> None:
    """The 27% holds the effects on the TFR: 120.37 x 0.50% leaves the quota."""
    event = OvertimeEvent(
        _DAY, _TEN, kind=OvertimeKind.SUPPLEMENTARY, non_occasional=True
    )

    assert tfr_quota(_run(part_time=True)) == Decimal("56.85")
    assert tfr_quota(_run(event, part_time=True)) == Decimal("56.25")


@pytest.mark.parametrize(
    ("event", "pay"),
    [
        (NightShiftEvent(_DAY, shifts=3, service="oltre_4_ore"), "37.17"),
        (NightShiftEvent(_DAY, shifts=2, service="da_2_a_4_ore"), "12.40"),
        (NightShiftEvent(_DAY, hours=_TEN, service="custodia_notturna"), "9.48"),
        (ShiftWorkEvent(_DAY, hours=_EIGHT, kind=ShiftKind.NIGHT), "7.58"),
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(12)), "18.60"),
        (StandbyEvent(_DAY, StandbyKind.HOURS, Decimal(5)), "7.75"),
        (StandbyEvent(_DAY, StandbyKind.NIGHT, Decimal(2)), "40.00"),
    ],
    ids=[
        "long-nights",
        "short-nights",
        "custody",
        "rotating-shift",
        "on-call-12-hours",
        "on-call-5-hours",
        "nights-in-the-structure",
    ],
)
def test_the_night_the_shift_and_the_standby(event: WorkEvent, pay: str) -> None:
    """Flat amounts of arts. 54, 57 and 58, shares of the hour of arts. 54 and 56."""
    assert _paid(event) == Decimal(pay)
