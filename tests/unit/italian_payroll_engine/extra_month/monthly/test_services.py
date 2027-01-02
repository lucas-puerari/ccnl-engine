"""When a month pays its own ratei and which days count in it."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.calendar.services import effective_calendar
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.events import AbsenceEvent, MonthlyRateiEvent
from italian_payroll_engine.extra_month.balance.models import ExtraMonthWindow
from italian_payroll_engine.extra_month.models import MonthAccrualRule
from italian_payroll_engine.extra_month.monthly.services import (
    paid_days,
    run_ratei,
    year_ratei,
)
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId
from tests.unit.italian_payroll_engine.builders import year_plan

if TYPE_CHECKING:
    from italian_payroll_engine.event.facade import WorkEvent
    from italian_payroll_engine.extra_month.accrual.models import ExtraMonthAccrual

_COMMERCIO = load_ccnl("commercio-confcommercio")
_CONSENT = MonthlyRateiEvent(date(2026, 3, 15))


def _march(
    *events: WorkEvent,
    started_on: date = date(2020, 1, 1),
    ended_on: date | None = None,
) -> tuple[ExtraMonthAccrual, ...]:
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employment_period=EmploymentPeriod(started_on, ended_on),
        events=events,
    )
    return run_ratei(request, _COMMERCIO)


@pytest.mark.parametrize(
    ("started_on", "ended_on", "expected"),
    [
        (date(2020, 1, 1), None, 1),
        (date(2020, 1, 1), date(2026, 5, 31), 1),
        (date(2026, 3, 25), None, 0),
    ],
    ids=["ongoing", "ends-later", "seven-days-after-hire"],
)
def test_a_month_before_the_end_pays_only_accrued_ratei(
    started_on: date, ended_on: date | None, expected: int
) -> None:
    """A full March earns one rateo of each extra month; seven days do not."""
    accruals = _march(_CONSENT, started_on=started_on, ended_on=ended_on)
    assert [a.accrued for a in accruals] == [expected, expected]


def test_the_month_the_employment_ends_pays_none_by_consent() -> None:
    """Ended 31 March: the end pays those ratei with the others."""
    assert _march(_CONSENT, ended_on=date(2026, 3, 31)) == ()


def test_a_month_absent_without_pay_matures_no_rateo() -> None:
    """Commercio takes unpaid days off: all 22 days of March, 176 hours."""
    absence = AbsenceEvent(
        date(2026, 3, 1),
        hours=Decimal(176),
        end_date=date(2026, 3, 31),
        hourly_rate=Decimal(10),
    )
    assert [a.accrued for a in _march(_CONSENT, absence)] == [0, 0]


def test_run_counts_no_rateo_for_a_month_off_in_a_vertical_pattern() -> None:
    """A vertical part-time worker does not accrue in an inactive March."""
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        employment_period=EmploymentPeriod(date(2020, 1, 1)),
        work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {3}),
        events=(_CONSENT,),
    )
    assert [a.accrued for a in run_ratei(request, _COMMERCIO)] == [0, 0]


def test_paid_days_keep_each_extra_months_own_prior_exclusions() -> None:
    """Prior exclusions for the fourteenth must not move to the thirteenth."""
    prior = date(2026, 2, 20)
    window = ExtraMonthWindow(
        kind=ExtraMonthKind.FOURTEENTH,
        payment_year=2026,
        through=date(2026, 2, 28),
        matured=Decimal(1),
        kind_non_accruing_days=(prior,),
    )
    state = PeriodState(accrual=EmploymentAccrualState(extra_month_windows=(window,)))
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="commercio-confcommercio",
        level_code="4",
        opening_state=state,
        events=(_CONSENT,),
    )
    march = frozenset(date(2026, 3, day) for day in range(1, 32))
    assert paid_days(request) == {
        ExtraMonthKind.THIRTEENTH: march,
        ExtraMonthKind.FOURTEENTH: march | {prior},
    }


def test_declared_worker_category_selects_accrual_threshold() -> None:
    """Lavanderie operai accrue at 14 days; other categories need over 15."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="lavanderie-industriali-assosistema",
        level_code="A1",
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 3, 18)),
        events=(_CONSENT,),
    )
    assert [a.accrued for a in run_ratei(request, ccnl)] == [1]


def test_level_category_selects_accrual_threshold() -> None:
    """A level fixing operaio selects the 14-day rule without a declaration."""
    ccnl = load_ccnl("lavanderie-industriali-assosistema")
    level = ccnl.levels[0].model_copy(update={"category": WorkerCategory.OPERAIO})
    ccnl = ccnl.model_copy(update={"levels": (level, *ccnl.levels[1:])})
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="lavanderie-industriali-assosistema",
        level_code=level.code,
        employment_period=EmploymentPeriod(date(2026, 3, 18)),
        events=(_CONSENT,),
    )
    assert [a.accrued for a in run_ratei(request, ccnl)] == [1]


def test_the_year_plan_counts_no_rateo_for_a_month_not_worked() -> None:
    """A vertical part time off in March matures nothing there."""
    plan = year_plan(
        2026,
        "commercio-confcommercio",
        "4",
        events={3: (_CONSENT,)},
        work_pattern=WorkPattern(months=frozenset(range(1, 13)) - {3}),
    )
    calendar = effective_calendar(_COMMERCIO, 2026, None)

    ratei, _ = year_ratei(plan, calendar, MonthAccrualRule(), frozenset())

    (march,) = ratei.values()
    assert [a.accrued for a in march] == [0, 0]


def test_year_plan_leaves_the_end_month_to_settlement() -> None:
    """Consent in the termination month does not pay or mark that month paid."""
    plan = year_plan(
        2026,
        "commercio-confcommercio",
        "4",
        employment_period=EmploymentPeriod(date(2026, 3, 25), date(2026, 4, 30)),
        events={3: (_CONSENT,), 4: (MonthlyRateiEvent(date(2026, 4, 15)),)},
    )
    calendar = effective_calendar(_COMMERCIO, 2026, None)

    ratei, days = year_ratei(plan, calendar, MonthAccrualRule(), frozenset())

    # March has only seven employed days, below the default 15-day threshold.
    assert {run: [a.accrued for a in values] for run, values in ratei.items()} == {
        "2026-03-regular": [0, 0]
    }
    assert days == frozenset(date(2026, 3, day) for day in range(1, 32))
