"""Commercio, operatori di vendita: the diaria fissa in the paid absences.

Protocol art. 11 (2026 text, PDF p. 497): "La diaria fissa costituirà ad ogni
effetto per il 50% parte integrante della retribuzione".  The pay of these
absences is of the whole pay:

- art. 201 (p. 216): maternity up to "100% della retribuzione mensile netta cui
  la lavoratrice avrebbe avuto diritto in caso di normale svolgimento del
  rapporto";
- art. 17 (p. 40): "l'ultima retribuzione" and then "100% della retribuzione
  corrente" for the leave of a victim of gender violence;
- art. 161 c. 6 (p. 187): the permits past their deadline "con la retribuzione
  di fatto di cui all'art. 212"; art. 213 (p. 226): a pay "non variabile in
  relazione alle festività, ai permessi retribuiti";
- art. 170 (p. 191): the days of a poll "a tutti gli effetti, giorni di
  attività lavorativa";
- art. 182 (p. 202), the recall to arms: the treatment of L. 653/1940, no part
  of the diaria.

By hand, OV1, 1,717.04 a month, average diaria 1,000, half 500: a day 500 / 26
= 19.2308, an hour 500 / 168 = 2.9762.

Maternity since 1 February, March: INPS 1,717.04 x 14 / 12 / 30 = 66.7738 a
day, 80% of 31 days = 1,655.99, on the net basis 1,655.99 / (1 - 0.09757) =
1,835.03 gross; the target grows from 1,717.04, below it, to 2,217.04: 382.01.
From 16 March, fourteen days: 924.56 + 269.23 = 1,193.79 less 854.70 / 0.90243
= 947.11: 246.68.

Gender violence, five days and one of four hours: 5 x 19.2308 + 4 x 2.9762 =
108.06, the employer's; INPS 66.7738 x 5.5 = 367.26.  Five days from the 88.5th
of the leave, two and a half of INPS and two and a half of the CCNL: 96.15.

Permits: 16 hours of ROL 47.62; twelve for an exam 35.71.  Two days at the
polls at the weekend 2 x 2,217.04 / 26 = 170.54 (132.08 without), or 38.46 on
the two days of rest.  Twenty-two hours of 2025 paid in June: 22 x 2,217.04 /
168 = 290.33 (224.85 without).  Half time, eight hours of permit: 8 x 500 / 84
= 47.62.

Days no event states (``agreed_diaria_days``), a 26th each: Tuesday 2 June
2026, a holiday (art. 213), 19.23; with two days of union permit (protocol art.
23, p. 507, "permessi nella misura di quattro giorni all'anno") 57.69.

Sickness INPS does not recognise, 2 to 6 March: the waiting days 255.81; for
the other two the employer keeps its 50% of 132.08 = 66.04, but the half of the
diaria, which INPS never pays, is due whole: 38.46, 104.50 in all.  Since 1
October, average 3,000, March at half pay: 1,500 / 2 = 750.00, the half of
1,717.04 being below the INPS share.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.events import (
    GenderViolenceLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    LeaveTakenEvent,
    MaternityLeaveEvent,
    MilitaryRecallEvent,
    PollingDutyEvent,
    SicknessEpisode,
    StudyPermitEvent,
)
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from italian_payroll_engine.leave.study.models import StudyPermitKind
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from tests.knowledge.italian_payroll_engine.variable_pay import (
    test_commercio_agreed_diaria_illness_text as illness,
)

if TYPE_CHECKING:
    from italian_payroll_engine.event.types import WorkEvent

pytestmark = pytest.mark.census("commercio-confcommercio")

_BASE = InpsSicknessBase(Decimal("1717.04"), Decimal(0))
_DAY = date(2026, 3, 9)
_WEEK = tuple(date(2026, 3, day) for day in range(2, 7))
_WEEKEND = (date(2026, 3, 21), date(2026, 3, 22))
_NOTICE = "agreed_diaria_average_unknown"

_MONTH = MaternityLeaveEvent(date(2026, 2, 1), date(2026, 6, 30), _BASE)
_HALF_MONTH = MaternityLeaveEvent(date(2026, 3, 16), date(2026, 8, 15), _BASE)
_VIOLENCE = GenderViolenceLeaveEvent(
    days=_WEEK, hours=(LeaveHours(_DAY, Decimal(4)),), violence_base_pay=_BASE
)
_EXTENDED = GenderViolenceLeaveEvent(
    days=_WEEK, violence_base_pay=_BASE, days_taken_before=Decimal("87.5")
)
_ROL = LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(16))
_ROL_LATE = LeaveTakenEvent(date(2026, 3, 17), LeaveBucket.ROL, Decimal(16))
_STUDY = StudyPermitEvent(_DAY, StudyPermitKind.EXAM_PREPARATION, Decimal(12))
_PAID_DUTY = PollingDutyEvent(_WEEKEND, compensatory_rest=False)
_RESTED_DUTY = PollingDutyEvent(_WEEKEND, compensatory_rest=True)
_RECALL = MilitaryRecallEvent(date(2026, 3, 2), date(2026, 3, 6))
_DENIED = SicknessEpisode(
    "week", date(2026, 3, 2), date(2026, 3, 6), inps_recognized=False
)
_LONG_DENIED = SicknessEpisode(
    "long", date(2025, 10, 1), date(2026, 3, 31), inps_recognized=False
)

#: Event, average diaria, lines of the event, growth of the gross.
CASES: dict[str, tuple[WorkEvent, int, dict[str, str], str]] = {
    "maternity": (
        _MONTH,
        1000,
        {"abs": "1717.04", "inps": "1655.99", "intg": "382.01"},
        "382.01",
    ),
    "maternity-half-month": (
        _HALF_MONTH,
        1000,
        {"abs": "924.56", "inps": "854.70", "intg": "246.68"},
        "246.68",
    ),
    "violence": (
        _VIOLENCE,
        1000,
        {"abs": "330.20", "habs": "40.88", "inps": "367.26", "diaria": "108.06"},
        "108.06",
    ),
    "violence-extended": (
        _EXTENDED,
        1000,
        {"abs": "330.20", "inps": "166.93", "own": "165.10", "diaria": "96.15"},
        "96.15",
    ),
    "permit": (_ROL, 1000, {}, "47.62"),
    "study": (_STUDY, 1000, {}, "35.71"),
    "polls-paid": (_PAID_DUTY, 1000, {"duty": "170.54"}, "38.46"),
    "polls-rested": (_RESTED_DUTY, 1000, {}, "38.46"),
    "sickness-denied": (
        _DENIED,
        1000,
        {"abs": "330.20", "crnz": "255.81", "intg": "104.50"},
        "96.15",
    ),
    "sickness-denied-half-pay": (
        _LONG_DENIED,
        3000,
        {"abs": "1717.04", "intg": "750.00"},
        "750.00",
    ),
    "recall": (_RECALL, 1000, {"abs": "330.20"}, "0"),
}


@pytest.mark.parametrize(
    ("event", "average", "lines", "growth"), list(CASES.values()), ids=list(CASES)
)
def test_an_absence_holds_half_of_the_average(
    event: WorkEvent, average: int, lines: dict[str, str], growth: str
) -> None:
    """The employer's pay grows; the deduction and the insurer do not."""
    stated, none = (illness._run(3, event, Decimal(a)) for a in (average, 0))

    assert illness._lines(stated) == {k: Decimal(v) for k, v in lines.items()}
    assert stated.period_gross - none.period_gross == Decimal(growth)
    before = illness._lines(none)
    for line in {"abs", "habs", "inps", "own"} & set(before):
        assert before[line] == illness._lines(stated)[line]


@pytest.mark.parametrize(
    ("event", "growth"),
    [(_VIOLENCE, "155.68"), (illness._WEEK, "143.77")],
    ids=["violence", "sickness"],
)
def test_two_absences_of_a_month_add_up(event: WorkEvent, growth: str) -> None:
    """47.62 of permits with 108.06, or with 57.69 + 38.46; no deduction moves."""
    stated, none = (illness._run(3, event, Decimal(a), _ROL_LATE) for a in (1000, 0))

    assert stated.period_gross - none.period_gross == Decimal(growth)
    before, after = illness._lines(none), illness._lines(stated)
    for line in {"abs", "habs", "inps"} & set(before):
        assert before[line] == after[line]


def test_an_unstated_average_is_noticed_but_not_for_the_recall() -> None:
    """The gross of a zero average, with the notice of every absence it enters."""
    for name, (event, *_) in CASES.items():
        unstated = illness._run(3, event, None)

        assert (_NOTICE in {i.code for i in unstated.issues}) is (name != "recall")
        zero = illness._run(3, event, Decimal(0))
        assert unstated.period_gross == zero.period_gross


def run_june(average: Decimal | None, *, carried: bool = True) -> PeriodResult:
    """Return June 2026 with 22 hours of permits of 2025 left.

    Returns:
        The run that pays them when the employer carries the permits.
    """
    opening = PeriodState.zero()
    left = LeaveBalance(LeaveBucket.EX_FESTIVITA, 2025, Decimal(264), Decimal(0))
    opening = replace(
        opening, accrual=replace(opening.accrual, leave=LeaveAccount((left,)))
    )
    result = calculate_period(
        _request(average, month=6, opening_state=opening, carried=carried),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


def _request(
    average: Decimal | None, *, month: int, carried: bool = True, **changes: object
) -> PeriodCalculationRequest:
    return PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(20), permit_carryover=carried),
        period_id=PeriodId(2026, month),
        payment_date=date(2026, month, 27),
        ccnl_id="commercio-confcommercio",
        level_code="OV1",
        employment_period=EmploymentPeriod(date(2025, 1, 1)),
        agreed_diaria_average=average,
        **changes,  # type: ignore[arg-type]
    )


@pytest.mark.parametrize(("average", "paid"), [(0, "224.85"), (1000, "290.33")])
def test_the_permits_past_their_deadline(average: int, paid: str) -> None:
    """The hours lapsed are paid on the pay with the half."""
    result = run_june(Decimal(average))

    (item,) = [i for i in result.pay_items if i.kind == "leave_settlement_item"]
    assert item.amount == Decimal(paid)


def test_the_run_of_the_deadline_asks_the_average() -> None:
    """June asks it when the permits are carried, not when December pays them."""
    asked, other = run_june(None), run_june(None, carried=False)

    assert _NOTICE in {i.code for i in asked.issues}
    assert _NOTICE not in {i.code for i in other.issues}


def run_half_time(average: int) -> Decimal:
    """Return the gross of a half-time March with eight hours of permit.

    Returns:
        The gross of the run.
    """
    result = calculate_period(
        _request(
            Decimal(average),
            month=3,
            events=(LeaveTakenEvent(_DAY, LeaveBucket.ROL, Decimal(8)),),
            weekly_hours=WeeklyHours(Decimal(20)),
            full_time_weekly_hours=WeeklyHours(Decimal(40)),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result.period_gross


def test_an_hour_of_a_part_time_worker() -> None:
    """The monthly half is of 84 hours: 8 x 500 / 84 = 47.62."""
    assert run_half_time(1000) - run_half_time(0) == Decimal("47.62")


@pytest.mark.parametrize(
    ("days", "growth"), [("1", "19.23"), ("3", "57.69")], ids=["holiday", "union"]
)
def test_the_days_no_event_states(days: str, growth: str) -> None:
    """The half on 2 June, then also on two days of union permit."""
    stated, none = (run_days(a, Decimal(days)) for a in (1000, 0))

    assert stated.period_gross - none.period_gross == Decimal(growth)


def test_the_days_not_stated_are_noticed() -> None:
    """No half paid, a notice that does not block; zero days leave none."""
    unstated, zero = run_days(1000, None), run_days(1000, Decimal(0))

    assert unstated.period_gross == zero.period_gross
    (issue,) = (i for i in unstated.issues if i.code == "agreed_diaria_days_unknown")
    assert issue.blocks is False
    assert "agreed_diaria_days_unknown" not in {i.code for i in zero.issues}


def run_days(average: int, days: Decimal | None) -> PeriodResult:
    """Return June 2026 with ``days`` without the diaria and no event.

    Returns:
        The result of the run.
    """
    result = calculate_period(
        _request(Decimal(average), month=6, agreed_diaria_days=days, carried=False),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result
