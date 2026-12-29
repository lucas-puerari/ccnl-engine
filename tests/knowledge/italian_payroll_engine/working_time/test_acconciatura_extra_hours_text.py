"""Acconciatura: the hours of a part time, the flexible weeks, nights and holidays.

Renewal of 8 September 2014, PDF pages.

- Art. 19 lett. b (pp. 4-5), the elastic clauses: 10% on the hours moved, 15% with a
  notice of less than five days, out of the TFR; 3% and 4% on the weekends, 3% in July
  and August.
- Art. 19 lett. c (p. 5): "Tale lavoro supplementare, verrà compensato, salvo
  condizioni di miglior favore, con la maggiorazione forfettaria del 20%".  READING:
  the hours an elastic clause adds, for which lett. b prints no premium, take it too.
- Art. 17 (p. 16): "Per le ore prestate oltre l'orario contrattuale verrà corrisposta
  la maggiorazione del 10% da liquidare nei periodi di superamento dei medesimi", the
  hours being rested and the month unchanged.

CCNL of 3 October 2011, PDF pages.

- Art. 16 (p. 23): "lavoro notturno/festivo 35%"; on a Sunday "con riposo compensativo
  stabilito [...] una maggiorazione oraria del 10%".
- Art. 28 point 2 (p. 37): who works on the weekly rest has the premium and the rest.
- Art. 18 (p. 24), the bank: the hours of overtime "compresa la eventuale traduzione in
  termini di quantità oraria delle maggiorazioni", paid after twelve months.

Level 3 in March 2026, hired in January 2020: 1,495.25 / 173 = 8.643064 an hour.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.events import (
    HolidayWorkEvent,
    HolidayWorkKind,
    LeaveBucket,
    NightShiftEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    LeaveBalance,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"
_DAY = date(2026, 3, 12)
_HIRED = date(2020, 1, 1)


def test_four_supplementary_hours() -> None:
    """4 x 8.643064 x 1.20 = 41.49 to a worker on twenty hours a week."""
    hours = OvertimeEvent(_DAY, Decimal(4), kind=OvertimeKind.SUPPLEMENTARY)
    result = commercio_run(
        hours,
        ccnl_id=_ID,
        level_code="3",
        category=WorkerCategory.OPERAIO,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("41.49")]


def test_eight_hours_of_a_flexible_week() -> None:
    """8 x 8.643064 x 10% = 6.91, the premium alone."""
    hours = OvertimeEvent(_DAY, Decimal(8), kind=OvertimeKind.MULTIWEEK)
    result = commercio_run(
        hours, ccnl_id=_ID, level_code="3", category=WorkerCategory.OPERAIO
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal("6.91")]
    assert result.period_gross == Decimal("1502.16")


def _run(*events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    return commercio_run(
        *events, ccnl_id=_ID, level_code="3", category=WorkerCategory.OPERAIO, **worker
    )


_HALF: dict[str, Any] = {
    "weekly_hours": WeeklyHours(Decimal(20)),
    "full_time_weekly_hours": WeeklyHours(Decimal(40)),
}


@pytest.mark.parametrize(
    ("kind", "paid"),
    [
        (OvertimeKind.ELASTIC_PLACEMENT, "8.64"),
        (OvertimeKind.ELASTIC_PLACEMENT_SHORT_NOTICE, "12.96"),
        (OvertimeKind.ELASTIC_INCREASE, "103.72"),
        (OvertimeKind.ELASTIC_INCREASE_SHORT_NOTICE, "103.72"),
    ],
    ids=["moved", "moved-short-notice", "added", "added-short-notice"],
)
def test_ten_hours_of_the_elastic_clauses(kind: OvertimeKind, paid: str) -> None:
    """10 x 8.643064: 10% or 15% of it for the hours moved, 120% for those added."""
    result = _run(OvertimeEvent(_DAY, Decimal(10), kind=kind), **_HALF)

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]


def _tfr_base(*events: WorkEvent) -> Decimal:
    run = _run(*events, **_HALF)
    return next(
        Decimal(d.inputs["base"]) for d in run.decisions if d.capability == "tfr"
    )


@pytest.mark.parametrize(
    ("kind", "more"),
    [(OvertimeKind.ELASTIC_PLACEMENT, "0"), (OvertimeKind.ELASTIC_INCREASE, "103.72")],
    ids=["moved", "added"],
)
def test_the_tfr_of_regular_elastic_hours(kind: OvertimeKind, more: str) -> None:
    """The premium of lett. b holds every institute; the hours added are pay."""
    hours = OvertimeEvent(_DAY, Decimal(10), kind=kind, non_occasional=True)

    assert _tfr_base(hours) - _tfr_base() == Decimal(more)


@pytest.mark.parametrize(
    ("premium", "paid"), [("0.03", "2.59"), ("0.04", "3.46")], ids=["three", "four"]
)
def test_the_weekends_and_the_summer(premium: str, paid: str) -> None:
    """The caller states the premium of points 1 and 2: 10 x 8.643064 x 3% or 4%."""
    hours = OvertimeEvent(
        date(2026, 3, 14),
        Decimal(10),
        kind=OvertimeKind.ELASTIC_PLACEMENT,
        multiplier=Decimal(premium),
    )
    result = _run(
        hours,
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert amounts(result, "2026-03-regular_evt0") == [Decimal(paid)]


@pytest.mark.parametrize(
    ("event", "paid"),
    [
        (NightShiftEvent(_DAY, hours=Decimal(8)), "24.20"),
        (HolidayWorkEvent(_DAY, hours=Decimal(8)), "93.34"),
        (
            HolidayWorkEvent(_DAY, hours=Decimal(8), kind=HolidayWorkKind.REST_DAY),
            "24.20",
        ),
        (
            HolidayWorkEvent(_DAY, hours=Decimal(8), kind=HolidayWorkKind.SUNDAY),
            "6.91",
        ),
    ],
    ids=["night", "holiday", "rest-day", "sunday-with-rest"],
)
def test_eight_ordinary_hours(event: WorkEvent, paid: str) -> None:
    """8 x 8.643064 x 35%, with the hours on a holiday; 10% on a rested Sunday."""
    assert sum(amounts(_run(event), "2026-03-regular_evt0")) == Decimal(paid)


@pytest.mark.parametrize(
    ("kind", "banked"),
    [
        (OvertimeKind.WEEKDAY, 10),
        (OvertimeKind.NIGHT, 12),
        (OvertimeKind.HOLIDAY, 12),
    ],
    ids=["weekday", "night", "holiday"],
)
def test_the_overtime_put_in_the_bank(kind: OvertimeKind, banked: int) -> None:
    """Eight hours are ten or twelve of rest, and nothing is paid in the month."""
    result = _run(OvertimeEvent(_DAY, Decimal(8), kind=kind, banked=True))

    assert result.period_gross == Decimal("1495.25")
    assert [
        b.residual
        for b in result.closing_state.accrual.leave.balances
        if b.bucket is LeaveBucket.BANCA_ORE
    ] == [Decimal(banked)]


def test_the_bank_is_paid_in_december() -> None:
    """Ten hours left: 10 x 1,515.25 / 173 = 87.59."""
    left = LeaveBalance(LeaveBucket.BANCA_ORE, 2026, Decimal(120), Decimal(0))
    result = PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, 12),
            payment_date=date(2026, 12, 28),
            employment=Employment(
                ccnl_id=_ID,
                level_code="3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(_HIRED),
                seniority=SeniorityFact.since(_HIRED, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                roles=frozenset(),
            ),
            employer=EmployerProfile(headcount=Headcount(10)),
            opening_state=fresh_tax_year(2026, leave_balances=(left,)),
        )
    )

    assert amounts(result, "leave_banca_ore") == [Decimal("87.59")]
