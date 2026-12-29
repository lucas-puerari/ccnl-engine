"""A recovery of the trattamento integrativo ends when the credit is due again.

D.L. 3/2020 art. 1 c. 3 recovers the credit that "in sede di conguaglio [...] si
riveli non spettante": the conguaglio, that of the end of the employment and an
adjustment run after it included, settles what is due on the income of the year, not
a plan opened on an income that has changed since.

The workers are of level C3, metalmeccanici, in 2026: 1,200.00 a year up to
15,000 EUR, for the days of employment.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine, PayrollRun, PeriodFacts, PeriodInput
from italian_payroll_engine.balance.obligation.models import TRATTAMENTO_RECOVERY
from italian_payroll_engine.events import AbsenceEvent, BonusEvent, OvertimeEvent
from italian_payroll_engine.inputs import (
    CurrentYearTaxFacts,
    EmploymentPeriod,
    WeeklyHours,
)
from tests.unit.italian_payroll_engine.builders import EMPLOYER_50, year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_CCNL = "metalmeccanico-federmeccanica"
_FULL_TIME = WeeklyHours(Decimal(40))


def test_the_end_of_the_employment_pays_the_credit_due() -> None:
    """27 hours, employed to 30 September: 1,200 x 273 / 365 = 897.53 due.

    A bonus of 3,500.00 in May opens a recovery; the unpaid absences from July
    bring the income back, so September pays 897.53 less the 199.47 still held.
    """
    events: dict[str, tuple[WorkEvent, ...]] = {
        f"2026-{month:02d}-regular": (
            AbsenceEvent(
                event_date=date(2026, month, 10),
                hours=Decimal(100),
                hourly_rate=Decimal("12.50"),
            ),
        )
        for month in (7, 8, 9)
    }
    events["2026-05-regular"] = (BonusEvent(date(2026, 5, 10), Decimal(3500)),)
    results = (
        PayrollEngine
        .bundled()
        .calculate_competence_year(
            year_plan(
                2026,
                _CCNL,
                "C3",
                weekly_hours=WeeklyHours(Decimal(27)),
                full_time_weekly_hours=_FULL_TIME,
                employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 9, 30)),
                events=events,
            )
        )
        .period_results
    )
    august, september = (result.closing_state.cash for result in results[-2:])
    plan = august.obligations.recovery_of(2026, TRATTAMENTO_RECOVERY)

    assert plan is not None
    assert plan.residual == august.trattamento.net == Decimal("199.47")
    assert september.trattamento.net == Decimal("897.53")
    assert september.obligations.recoveries == ()
    (paid,) = (i.amount for i in results[-1].pay_items if "tratt" in i.item_id)
    assert paid == Decimal("698.06")


def test_an_adjustment_pays_the_credit_due_again() -> None:
    """20 hours, 22,000 EUR of rent stated in December and then corrected.

    The thirteenth takes the first eighth of 1,107.70, 138.46; the adjustment pays
    1,200.00 less the 969.24 held.
    """
    plan = year_plan(
        2026,
        _CCNL,
        "C3",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=_FULL_TIME,
    )
    engine = PayrollEngine.bundled()
    state = engine.calculate_competence_year(plan).period_results[-2].closing_state
    alone = CurrentYearTaxFacts.employment_only(2026, date(2026, 12, 1))
    overtime = OvertimeEvent(
        event_date=date(2026, 12, 29), hours=Decimal(4), hourly_rate=Decimal(15)
    )
    amounts = []
    for run, facts, income in (
        (
            PayrollRun.thirteenth(2026, 12),
            PeriodFacts(),
            replace(alone, other_income=Decimal(22000)),
        ),
        (PayrollRun.adjustment(2026, 12), PeriodFacts(events=(overtime,)), alone),
    ):
        result = engine.calculate_period(
            PeriodInput(
                run=run,
                payment_date=date(2026, 12, 30),
                employment=plan.employment,
                employer=EMPLOYER_50,
                facts=facts,
                opening_state=state,
                current_year=income,
            )
        )
        state = result.closing_state
        amounts += [i.amount for i in result.pay_items if "tratt" in i.item_id]

    assert amounts == [Decimal("-138.46"), Decimal("230.76")]
    assert state.cash.trattamento.net == Decimal(1200)
    assert state.cash.obligations.recovery_of(2026, TRATTAMENTO_RECOVERY) is None
