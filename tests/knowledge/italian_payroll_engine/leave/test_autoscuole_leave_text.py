"""Autoscuole UNASCA: ferie, abolished holidays, study, maternity, violence.

Read on the page images of the CCNL of 28 February 2023.  Level 4 in 2026
before the renewal: 1,509.81 a month, 1509.81 / 170 = 8.881235 an hour.

- Art. 22 cc. 2 and 4 (p. 21): 22 days a year on a five-day week, 26 on a
  six-day week, a twelfth for each month of more than 15 days.  Hired on 15
  June (16 days) the month counts, on 16 June (15 days) it does not.
- Art. 12 cc. 1 and 3 (p. 16): four groups of eight hours a year; those not
  taken are paid by January of the next year.  24 hours left: 213.15.
- Art. 22 cc. 5-6 (pp. 21-22): the ferie left at the end are paid, the days
  rounded up to the second decimal.  Five months, from 1 January to 31 May
  2026: 22 x 5/12 = 9.1667, so 9.17 x 1509.81 / 22 = 629.32; on six days 26 x
  5/12 = 10.8333, so 10.84 x 1509.81 / 26 = 629.47.  The abolished holidays, 32
  x 5/12 = 13.3333 hours, 118.42.
- Art. 21 c. 2 (p. 21): 30 hours a year to prepare the exams, in proportion for
  a part-time worker (art. 42 c. 14, p. 46).
- Art. 24 c. 2 (p. 28): the INPS indemnity topped up to the net monthly pay
  "salvo che l'indennità economica dell'INPS non raggiunga un importo
  superiore".  The daily base holds the ratei of the 13th and 14th: 1509.81 / 30
  x 14/12 = 58.71483, at 80%.  February, 28 days: INPS 1315.21, over 0.905433
  (9.19% and a third of 0.80% for the FIS) 1452.58, top-up 57.23.  March, 31
  days: 1456.13, over it 1608.21, above the pay: nothing.  The clause pays the
  whole "periodo di astensione obbligatoria", most often five months.  From
  1 October 2025 to 28 February 2026 they are 151 days, and the 28th has its
  share too: 57.23.  From 1 July to 30 November 2026 they are 153; INPS on the
  pay of June gives 1409.16, over 0.905433 1556.34, and the new pay is 1649.81:
  93.47.  A birth expected on 15 November 2025 and born on the 29th carries the
  leave of 15 September from 14 to 28 February 2026 (D.Lgs. 151/2001 art. 16 c.
  1 b): the whole month again, 57.23.
- Art. 24 c. 6 (p. 28): 40% of the monthly pay in the first 30 days.  June at
  30%: INPS 58.71483 x 30 x 30% = 528.43, the target 603.92, top-up 75.49.
- Art. 48 (p. 58): three months at the last pay, the leave of art. 24 D.Lgs.
  80/2015 INPS pays.  Five days: 58.71483 x 5 = 293.57, nothing of the employer.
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
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveBucket,
    MaternityLeaveEvent,
    ParentalLeaveEvent,
    ParentalLeaveTaken,
    StudyPermitEvent,
    StudyPermitKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

_HIRED = date(2025, 1, 2)


def _run(
    month: int,
    *events: WorkEvent,
    hired: date = _HIRED,
    ended: date | None = None,
    week_days: int = 5,
    hours: str = "39",
    opening: PeriodState | None = None,
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id="autoscuole-unasca",
                level_code="4",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired, ended),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                weekly_hours=WeeklyHours(Decimal(hours)),
                full_time_weekly_hours=WeeklyHours(Decimal(39)),
                full_time_week_days=week_days,
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            facts=PeriodFacts(events=events),
            opening_state=opening or fresh_tax_year(2026),
        )
    )


def _items(result: PeriodResult, prefix: str) -> dict[str, Decimal]:
    return {
        i.item_id.removeprefix(prefix): i.amount
        for i in result.pay_items
        if i.item_id.startswith(prefix)
    }


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("hired", "week_days", "twelfths"),
    [
        (_HIRED, 5, 22),
        (_HIRED, 6, 26),
        (date(2026, 6, 15), 5, 22),
        (date(2026, 6, 16), 5, 0),
    ],
    ids=["five-days", "six-days", "16-days", "15-days"],
)
def test_the_ferie_of_the_year(hired: date, week_days: int, twelfths: int) -> None:
    """A month accrues a twelfth of the 22 or 26 days, or nothing."""
    account = _run(6, hired=hired, week_days=week_days).closing_state.accrual.leave
    (ferie,) = (b for b in account.balances if b.bucket is LeaveBucket.FERIE)
    assert (ferie.accrued_twelfths, ferie.exact) == (Decimal(twelfths), True)


@pytest.mark.census("autoscuole-unasca")
def test_january_pays_the_abolished_holidays_left() -> None:
    """24 of the 32 hours of 2025 left: 24 x 8.881235."""
    left = LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(384), Decimal(96))
    result = _run(1, opening=fresh_tax_year(2026, leave_balances=(left,)))
    assert _items(result, "leave_") == {
        "ex_festivita_2026-01-regular": Decimal("213.15")
    }


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("week_days", "yearly", "ferie"),
    [(5, 22, "629.32"), (6, 26, "629.47")],
    ids=["five-days", "six-days"],
)
def test_the_leave_left_at_the_end(week_days: int, yearly: int, ferie: str) -> None:
    """Five twelfths of the ferie, to the hundredth of a day, and of the hours."""
    opening = fresh_tax_year(
        2026,
        leave_balances=(
            LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(4 * yearly), Decimal(0)),
            LeaveBalance(LeaveBucket.EX_FESTIVITA, 2026, Decimal(128), Decimal(0)),
        ),
    )
    result = _run(
        5,
        hired=date(2026, 1, 1),
        ended=date(2026, 5, 31),
        week_days=week_days,
        opening=opening,
    )
    assert _items(result, "leave_") == {
        "ferie_2026-05-regular": Decimal(ferie),
        "ex_festivita_2026-05-regular": Decimal("118.42"),
    }


@pytest.mark.census("autoscuole-unasca")
def test_the_hours_to_prepare_an_exam() -> None:
    """Thirty hours keep the pay; one more is refused; fifteen at half time."""

    def permit(hours: str, before: str) -> StudyPermitEvent:
        kind = StudyPermitKind.EXAM_PREPARATION
        return StudyPermitEvent(
            date(2026, 6, 10), kind, Decimal(hours), Decimal(before)
        )

    assert _run(6, permit("8", "22")).period_net == _run(6).period_net
    with pytest.raises(InvalidInputError):
        _run(6, permit("1", "30"))
    with pytest.raises(InvalidInputError):
        _run(6, permit("1", "15"), hours="19.5")


@pytest.mark.census("autoscuole-unasca")
def test_the_maternity_leave() -> None:
    """A top-up in February, none in March: the indemnity is above the pay."""
    leave = MaternityLeaveEvent(date(2026, 1, 1), date(2026, 5, 31))
    february, march = (_items(_run(m, leave), f"2026-0{m}-regular_") for m in (2, 3))
    assert (february["evt0_inps"], february["evt0_intg"]) == (
        Decimal("1315.21"),
        Decimal("57.23"),
    )
    assert (march["evt0_inps"], march.get("evt0_intg")) == (Decimal("1456.13"), None)


@pytest.mark.census("autoscuole-unasca")
@pytest.mark.parametrize(
    ("leave", "month", "top_up"),
    [
        pytest.param(
            MaternityLeaveEvent(date(2025, 10, 1), date(2026, 2, 28)),
            2,
            "57.23",
            id="151-days",
        ),
        pytest.param(
            MaternityLeaveEvent(
                date(2026, 7, 1),
                date(2026, 11, 30),
                InpsSicknessBase(
                    theoretical_pay=Decimal("1509.81"), recurring_annual=Decimal(0)
                ),
            ),
            11,
            "93.47",
            id="153-days",
        ),
        pytest.param(
            MaternityLeaveEvent(date(2025, 9, 15), date(2026, 2, 28)),
            2,
            "57.23",
            id="late-birth",
        ),
    ],
)
def test_the_top_up_lasts_the_whole_leave(
    leave: MaternityLeaveEvent, month: int, top_up: str
) -> None:
    """The days past the 150th, or past the fifth month, are like the others."""
    items = _items(_run(month, leave), f"2026-{month:02d}-regular_")
    assert items["evt0_intg"] == Decimal(top_up)


@pytest.mark.census("autoscuole-unasca")
def test_the_parental_leave_reaches_forty_percent() -> None:
    """A child of six: INPS at 30%, the employer up to 40% of the pay."""
    leave = ParentalLeaveEvent(
        date(2026, 6, 1),
        date(2026, 6, 30),
        date(2020, 1, 10),
        ParentalLeaveTaken(0, 0, 0),
        topped_up_days_before=0,
    )
    items = _items(_run(6, leave), "2026-06-regular_")
    assert (items["evt0_inps"], items["evt0_intg"]) == (
        Decimal("528.43"),
        Decimal("75.49"),
    )


@pytest.mark.census("autoscuole-unasca")
def test_the_leave_for_gender_violence() -> None:
    """Five days at the last pay, advanced for INPS and with no share of its own."""
    days = tuple(date(2026, 6, day) for day in range(8, 13))
    items = _items(_run(6, GenderViolenceLeaveEvent(days=days)), "2026-06-regular_")
    assert (items["evt0_inps"], items.get("evt0_intg")) == (Decimal("293.57"), None)
