"""Local Authority paid hours and thirteenth ratei from the contract.

2022-2024 Arts. 34(1), 35(8), PDF pp. 47, 50: 150 approved study hours
in a calendar year and a 6-hour parental day, or 3 hours at half time.
2025-2027 Art. 29(2-bis), (7), pp. 37-38: count parental days whole for
the thirteenth, including days that did not pay the whole salary.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodFacts,
    PeriodInput,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    HourlyParentalLeaveEvent,
    LeaveHours,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    StudyPermitEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    Permanent,
    TerminationCause,
    WeeklyHours,
    WorkPattern,
)
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.sickness.models import SicknessEpisode
from tests.knowledge.italian_payroll_engine.employment.builders import (
    commercio_run,
    gross_before_public_tfr,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("funzioni-locali-aran")

_ID = "funzioni-locali-aran"
_DAY = date(2026, 3, 2)
_STUDY = frozenset({"standard_study_permit_approved"})


def test_approved_standard_study_permit_keeps_monthly_pay() -> None:
    """Two approved hours use the last of 150 and leave EUR 2,051.69 gross."""
    event = StudyPermitEvent(
        _DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(2), Decimal(148)
    )
    result = commercio_run(event, ccnl_id=_ID, level_code="ISTRUTTORI", roles=_STUDY)
    (decision,) = [
        d for d in result.decisions if d.reason_code == "paid_in_monthly_pay"
    ]
    assert decision.inputs["hours_granted"] == Decimal(150)
    assert gross_before_public_tfr(result, paid=True) == Decimal("2051.69")


def test_study_permit_does_not_exceed_the_approved_bank() -> None:
    """The third hour after 148 used is not an entitlement to paid leave."""
    event = StudyPermitEvent(
        _DAY, StudyPermitKind.RIGHT_TO_STUDY, Decimal(3), Decimal(148)
    )
    with pytest.raises(InvalidInputError, match="against 2 left of the 150"):
        commercio_run(event, ccnl_id=_ID, level_code="ISTRUTTORI", roles=_STUDY)


def _hourly(part: Decimal, piece: Decimal) -> PeriodResult:
    """Attempt an hourly parental leave at the end of the employer supplement.

    Returns:
        The March run with two pieces of the requested length.
    """
    event = HourlyParentalLeaveEvent(
        (LeaveHours(_DAY, piece), LeaveHours(date(2026, 3, 3), piece)),
        date(2025, 6, 1),
        ParentalLeaveTaken(29, 29, 0),
        piece * 2,
        protection_ended_on=date(2025, 9, 1),
        topped_up_days_before=Decimal(29),
        local_hourly_agreement=False,
    )
    return commercio_run(
        event,
        ccnl_id=_ID,
        level_code="ISTRUTTORI",
        weekly_hours=WeeklyHours(36 * part),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )


@pytest.mark.parametrize(
    ("part", "piece", "amount"),
    [("1", "3", "78.91"), ("0.5", "1.5", "39.46")],
    ids=["six-hours", "half-time-three-hours"],
)
def test_parental_last_full_day_can_be_taken_in_hours(
    part: str, piece: str, amount: str
) -> None:
    """Two hourly pieces are one fully paid day at either working fraction."""
    result = _hourly(Decimal(part), Decimal(piece))
    (decision,) = [d for d in result.decisions if d.capability == "parental_leave"]
    assert decision.inputs["deduction"] == decision.inputs["paid"] == Decimal(amount)


def test_parental_minimum_is_one_hour_even_for_shorter_schedules() -> None:
    """A half-hour request cannot draw on the parental bank."""
    with pytest.raises(InvalidInputError, match="at least 1 hour"):
        _hourly(Decimal("0.5"), Decimal("0.5"))


def _exit(year: int, *events: ParentalLeaveEvent) -> PeriodResult:
    last = date(year, 3, 31)
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(year, 3),
            payment_date=last,
            employment=Employment(
                ccnl_id=_ID,
                level_code="ISTRUTTORI",
                employment_period=EmploymentPeriod(
                    date(year, 1, 1), last, TerminationCause.MUTUAL_AGREEMENT
                ),
                contract_type=Permanent(),
            ),
            employer=EmployerProfile(Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def test_part_year_thirteenth_is_paid_at_the_exit_rate() -> None:
    """2019-2021 Art. 75(5), p. 96: EUR 2,019.63 x 90/365 = 497.99."""
    result = _exit(2026)
    (amount,) = [i.amount for i in result.pay_items if i.kind == "extra_month_earning"]
    assert amount == Decimal("497.99")


def test_reduced_parental_pay_does_not_reduce_the_2027_thirteenth() -> None:
    """Five days lose 401.53 - 321.22, but thirteenth remains 2,055.86 x 90/365."""
    leave = ParentalLeaveEvent(
        date(2027, 3, 2),
        date(2027, 3, 6),
        date(2026, 6, 1),
        ParentalLeaveTaken(30, 30, 0),
        protection_ended_on=date(2026, 9, 1),
        topped_up_days_before=30,
    )
    result = _exit(2027, leave)
    assert [i.amount for i in result.pay_items if i.kind == "absence_deduction"] == [
        Decimal("401.53")
    ]
    assert [
        i.amount for i in result.pay_items if i.kind == "absence_integration_item"
    ] == [Decimal("321.22")]
    assert [i.amount for i in result.pay_items if i.kind == "extra_month_earning"] == [
        Decimal("506.92")
    ]


def test_vertical_maternity_keeps_the_whole_contracted_month() -> None:
    """Art. 55(9-bis)(d), p. 78: three days a week, 60% salary for all March."""
    event = MaternityLeaveEvent(date(2026, 3, 1), date(2026, 3, 31))
    result = commercio_run(
        event,
        ccnl_id=_ID,
        level_code="ISTRUTTORI",
        weekly_hours=WeeklyHours(Decimal("21.6")),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=5,
        work_pattern=WorkPattern(
            weekday_hours=(Decimal("7.2"),) * 3 + (Decimal(0),) * 4
        ),
    )
    assert gross_before_public_tfr(result, paid=True) == Decimal("1231.02")
    (decision,) = [d for d in result.decisions if d.capability == "maternity_leave"]
    assert decision.inputs["first_day"] == "2026-03-01"
    assert decision.inputs["last_day"] == "2026-03-31"


@pytest.mark.parametrize(
    "reason", ["doctoral_leave", "documented_family_leave"], ids=["doctorate", "family"]
)
def test_approved_unpaid_leave_pays_no_salary(reason: str) -> None:
    """Art. 51(2-3), p. 63: March salary 2,051.69 is not payable."""
    leave = AbsenceEvent(
        date(2026, 3, 1),
        Decimal(156),
        end_date=date(2026, 3, 31),
        no_pay_due=True,
        suspends_accrual=True if reason == "doctoral_leave" else None,
        reason=reason,
    )
    result = commercio_run(leave, ccnl_id=_ID, level_code="ISTRUTTORI")
    assert result.unpaid_absence_deduction == Decimal("2051.69")
    assert result.paid_gross == Decimal(0)
    balance = result.closing_state.accrual.leave.balance(LeaveBucket.FERIE, 2026)
    assert balance.accrued == Decimal(0)


def test_only_overdue_unrecovered_short_leave_is_deducted() -> None:
    """Art. 42(3), p. 52: three January hours less one recovered cost 26.30."""
    timely = commercio_run(ccnl_id=_ID, level_code="ISTRUTTORI")
    overdue = commercio_run(
        AbsenceEvent(
            date(2026, 3, 31),
            Decimal(2),
            no_pay_due=True,
            suspends_accrual=False,
            reason="overdue_short_leave",
        ),
        ccnl_id=_ID,
        level_code="ISTRUTTORI",
    )
    assert timely.unpaid_absence_deduction == Decimal(0)
    assert overdue.unpaid_absence_deduction == Decimal("26.30")
    assert gross_before_public_tfr(overdue, paid=True) == Decimal("2025.39")


def test_illness_interrupting_training_leave_restores_sick_pay() -> None:
    """Art. 47(7), p. 59: interruption restores 2,019.63 / 26 in sick pay."""
    unpaid = AbsenceEvent(
        _DAY, Decimal("7.2"), working_days=1, no_pay_due=True, suspends_accrual=True
    )
    leave = commercio_run(unpaid, ccnl_id=_ID, level_code="ISTRUTTORI")
    sick = commercio_run(
        SicknessEpisode("training-interruption", _DAY, _DAY),
        ccnl_id=_ID,
        level_code="ISTRUTTORI",
    )
    assert gross_before_public_tfr(leave, paid=True) == Decimal("1972.78")
    assert gross_before_public_tfr(sick, paid=True) == Decimal("2050.46")
    assert [i.amount for i in sick.pay_items if i.kind == "sickness_item"] == [
        Decimal("77.68")
    ]
