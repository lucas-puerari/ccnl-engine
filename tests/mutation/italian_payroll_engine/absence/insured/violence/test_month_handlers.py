"""The leave of a CCNL that adds months, and the pay before a leave INPS pays.

Acconciatura level 3, hired in January 2020: 1,472.00 of minimo and 23.25 of
increments, 1,495.25 a month, 173 hours; art. 61 bis pays 30% of the minimo for two
months.  Commercio art. 17 adds ninety days.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.violence.handlers import (
    VIOLENCE_BASE_LIMITATION,
    _clause_pay,
)
from italian_payroll_engine.absence.insured.violence.rules import DayShare
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.events import GenderViolenceLeaveEvent, LeaveHours
from italian_payroll_engine.inputs import WorkerCategory
from italian_payroll_engine.sickness.term.rules import DailyQuota
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_ID = "acconciatura-estetica-confartigianato"


def _run(event: GenderViolenceLeaveEvent, ccnl_id: str, month: int) -> PeriodResult:
    level, category = (
        ("3", WorkerCategory.OPERAIO)
        if ccnl_id == _ID
        else ("4", WorkerCategory.IMPIEGATO)
    )
    return commercio_run(
        event, ccnl_id=ccnl_id, month=month, level_code=level, category=category
    )


def _days(first: date, last: date) -> tuple[date, ...]:
    span = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return tuple(day for day in span if day.weekday() <= 4)


def _posted(result: PeriodResult) -> dict[str, Decimal]:
    return {
        i.item_id.rsplit("_", 1)[-1]: i.amount
        for i in result.pay_items
        if "_evt0_" in i.item_id
    }


def test_a_month_with_a_day_by_the_hour_is_its_hours() -> None:
    """20 days of 8 hours, 160 / 173 of the month, and 4 hours of 31 August.

    Deducted 1,382.89 and 34.57; paid 30% of 164 hours of 1,472.00 / 173, 418.63.
    """
    leave = GenderViolenceLeaveEvent(
        days=_days(date(2026, 8, 3), date(2026, 8, 28)),
        hours=(LeaveHours(date(2026, 8, 31), Decimal(4)),),
        days_taken_before=Decimal(90),
    )
    posted = _posted(_run(leave, _ID, 8))

    assert sorted(posted.values()) == [
        Decimal("34.57"),
        Decimal("418.63"),
        Decimal("1382.89"),
    ]


def test_a_month_inps_pays_is_its_days() -> None:
    """21 days of 8 hours of August, 168 / 173, and nothing of the firm.

    1,429.46 of the minimo and 22.58 of the increments.
    """
    leave = GenderViolenceLeaveEvent(days=_days(date(2026, 8, 3), date(2026, 8, 31)))
    posted = _posted(_run(leave, _ID, 8))

    assert posted["abs"] == Decimal("1452.04")
    assert "own" not in posted


@pytest.mark.parametrize(("minimum", "expected"), [(False, "90"), (True, "100")])
def test_a_closing_deduction_only_adjusts_the_ordinary_employer_target(
    minimum: bool, expected: str
) -> None:
    """One quota is 100; only the full-wage target follows a deduction of 90."""
    work = load_ccnl("commercio-confcommercio").work_rules
    assert work is not None
    assert work.insured_absence is not None
    rules = work.insured_absence.gender_violence
    assert rules is not None
    day, next_day = date(2026, 8, 3), date(2026, 8, 4)
    pay = MonthPay(
        MonthlyPayChain(Decimal(2600), Decimal(0), ()),
        DailyQuota(DailyDivisorMethod.BY_26, Decimal(26)),
        0,
        Decimal(0),
    )
    assert _clause_pay(
        (
            DayShare(day, False, Decimal(0), Decimal(1)),
            DayShare(next_day, True, Decimal("0.5"), Decimal(0)),
        ),
        GenderViolenceLeaveEvent((day,)),
        pay,
        rules.model_copy(update={"of_minimum": minimum}),
        HourlyTerms(),
        Decimal(173),
        adjustment=Decimal(-10),
    ) == Decimal(expected)


@pytest.mark.parametrize("ccnl_id", [_ID, "commercio-confcommercio"])
@pytest.mark.parametrize(("before", "asked"), [("89", True), ("90", False)])
def test_the_pay_before_is_asked_for_a_day_of_inps(
    ccnl_id: str, before: str, asked: bool
) -> None:
    """The base of the indemnity: no day of INPS, no fact and no limitation."""
    leave = GenderViolenceLeaveEvent(
        days=_days(date(2026, 3, 2), date(2026, 3, 6)),
        days_taken_before=Decimal(before),
    )
    result = _run(leave, ccnl_id, 3)
    named = {b.detail.split("/")[-1] for b in result.blockers}

    assert bool(named & {"violence_base_pay", VIOLENCE_BASE_LIMITATION}) is asked
