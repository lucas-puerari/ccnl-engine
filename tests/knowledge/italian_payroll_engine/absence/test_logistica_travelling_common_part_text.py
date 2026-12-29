"""Logistica, the clauses of the common part for the travelling staff.

Testo unico of 25 September 2025 (PDF 99d743d09249).  No clause leaves out the
travelling staff:

- art. 10 c. 3 (p. 30), a rest moved without the notice: "una maggiorazione
  del 40%" for the day "in cui avrebbe dovuto avere il riposo";
- art. 22 c. 3 (p. 44): "30 ore annue di permessi retribuiti"; c. 6: "200 ore
  triennali ciascuno, che potranno anche essere utilizzate in un solo anno";
- art. 48 cc. 5 and 7 (p. 63), gender violence: "un periodo massimo di cinque
  mesi", "retribuito con un'indennità corrispondente all'ultima retribuzione".
  INPS pays three months, 90 working days, the employer the 60 of the others;
- cooperative section, art. 9 c. 4 (p. 98): "le ore eccedenti le 504 nel
  trimestre saranno pagate con la retribuzione ordinaria maggiorata del 30%".

Level B3, June 2026: 1,970.37 of minimo and 40.00 of EPA, 2,010.37, the EDR of
2021 out of the quotas.  An hour is 2,010.37 / 168 = 11.966488: six hours at
40% are 28.72, ten at 130% are 155.56.  Five days at 1/22, element by element:
1,970.37 x 5/22 = 447.81 and 40.00 x 5/22 = 9.09, 456.90.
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
    HolidayWorkEvent,
    HolidayWorkKind,
    InpsSicknessBase,
    OvertimeEvent,
    StudyPermitEvent,
    StudyPermitKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("logistica-trasporto-confetra-viaggiante")

_HIRED = date(2025, 1, 1)
_WEEK = tuple(date(2026, 6, day) for day in range(8, 13))


def _run(*events: WorkEvent) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 6),
            payment_date=date(2026, 6, 26),
            employment=Employment(
                ccnl_id="logistica-trasporto-confetra-viaggiante",
                roles=frozenset(),
                level_code="B3",
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED, None),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20)),
            facts=PeriodFacts(events=events),
        )
    )


def _leave(before: int, days: tuple[date, ...] = _WEEK) -> GenderViolenceLeaveEvent:
    return GenderViolenceLeaveEvent(
        days=days,
        days_taken_before=Decimal(before),
        violence_base_pay=InpsSicknessBase(Decimal("2020.37"), Decimal(0)),
    )


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def test_the_fourth_and_fifth_month_are_paid_as_worked() -> None:
    """Past the 90 days: 456.90 deducted and paid back by the employer."""
    leave = _run(_leave(90))

    assert _items(leave, "absence_deduction") == [Decimal("456.90")]
    assert _items(leave, "absence_integration_item") == [Decimal("456.90")]
    assert leave.period_net == _run().period_net


def test_the_leave_ends_with_the_fifth_month() -> None:
    """150 days: the last five are paid, one more is refused."""
    assert _items(_run(_leave(145)), "absence_integration_item") == [Decimal("456.90")]
    with pytest.raises(InvalidInputError, match="the 60 the CCNL adds"):
        _run(_leave(150, _WEEK[:1]))


@pytest.mark.parametrize(
    ("kind", "hours"),
    [(StudyPermitKind.EXAM_PREPARATION, 30), (StudyPermitKind.RIGHT_TO_STUDY, 200)],
    ids=["thirty-a-year", "two-hundred-in-three-years"],
)
def test_the_study_permits_leave_the_pay_whole(
    kind: StudyPermitKind, hours: int
) -> None:
    """Every hour granted keeps the pay; one more is refused."""
    whole = StudyPermitEvent(_WEEK[0], kind, Decimal(8), Decimal(hours - 8))
    past = StudyPermitEvent(_WEEK[0], kind, Decimal(1), Decimal(hours))

    assert _run(whole).period_net == _run().period_net
    with pytest.raises(InvalidInputError):
        _run(past)


def test_a_rest_moved_without_notice_pays_forty_percent() -> None:
    """Art. 10 c. 3: six hours on the day of the missed rest, 28.72."""
    event = HolidayWorkEvent(
        date(2026, 6, 14),
        hours=Decimal(6),
        kind=HolidayWorkKind.REST_DAY,
        service="riposo_spostato",
    )

    assert _run(event).period_gross - _run().period_gross == Decimal("28.72")


def test_the_hours_over_504_a_quarter_pay_one_hundred_and_thirty_percent() -> None:
    """Cooperative section, art. 9 c. 4: 10 hours past the 504, 155.56."""
    event = OvertimeEvent(date(2026, 6, 30), Decimal(10))

    assert _run(event).period_gross - _run().period_gross == Decimal("155.56")
