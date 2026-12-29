"""Laterizi art. 10 punto 6 (CCNL 12 February 2020, PDF p. 28).

"È ammesso [...] il superamento dell'orario contrattuale individuale di
lavoro, dietro corresponsione di una maggiorazione del 27% computata su paga
base e contingenza, fino ad un massimo di 1 ora al giorno per i lavori
preparatori e complementari, come la messa a punto delle macchine e la loro
pulizia."  One hour a day over 40 weekly hours stays within 48, where the
weekday overtime of art. 67 pays the same 27% on the same base: the hour is
an OvertimeEvent of the weekday.  Operaio C, March 2026: hourly base of
minimo and contingenza 11.504, one hour 11.504 x 1.27 = 14.61; five hours
in the week (one a day) 73.05.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.working_time.inputs import OvertimeEvent, OvertimeKind

pytestmark = pytest.mark.census("laterizi-industria-f021")


def _paid(*events: OvertimeEvent) -> list[Decimal]:
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(50)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="laterizi-industria-f021",
            level_code="C",
            category=WorkerCategory.OPERAIO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2020, 1, 1), None),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if "_evt" in i.item_id]


def test_one_preparatory_hour_pays_27_percent_on_minimo_and_contingenza() -> None:
    """11.504 x 1.27 = 14.61."""
    hour = OvertimeEvent(
        date(2026, 3, 12),
        Decimal(1),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(40),
    )

    assert _paid(hour) == [Decimal("14.61")]


def test_one_hour_a_day_for_a_week_stays_within_48() -> None:
    """Monday to Friday, one hour after the 40 + the earlier ones: all at 27%."""
    week = tuple(
        OvertimeEvent(
            date(2026, 3, 9 + n),
            Decimal(1),
            kind=OvertimeKind.WEEKDAY,
            weekly_hours_before=Decimal(40 + n),
        )
        for n in range(5)
    )

    assert _paid(*week) == [Decimal("14.61")] * 5
