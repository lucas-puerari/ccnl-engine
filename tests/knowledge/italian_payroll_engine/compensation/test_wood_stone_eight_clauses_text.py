"""Worked amounts for the 2014 wood clauses on pages 35-60."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, TypedDict, Unpack

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.events import (
    LeaveBucket,
    OvertimeEvent,
    OvertimeKind,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    HomeWorkFacts,
    IndividualElement,
    WeeklyHours,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


class WoodOptions(TypedDict, total=False):
    """Optional employment facts of the worked examples."""

    roles: frozenset[str]
    weekly_hours: WeeklyHours
    full_time_weekly_hours: WeeklyHours
    individual_elements: tuple[IndividualElement, ...]


def _wood(
    *events: WorkEvent,
    facts: PeriodFacts | None = None,
    **changes: Unpack[WoodOptions],
) -> PeriodResult:
    """Run the January wood D manual-worker example.

    Returns:
        The calculated payroll period.
    """
    return commercio_run(
        *events,
        month=1,
        ccnl_id=_ID,
        level_code="D",
        category=WorkerCategory.OPERAIO,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
        facts=facts,
        **changes,
    )


def test_patron_is_on_contractual_calendar() -> None:
    """A stated Sunday patron adds 1,639.71 / 26 = EUR 63.07."""

    def quota(day: str | None) -> Decimal:
        result = commercio_run(
            month=1,
            ccnl_id=_ID,
            level_code="D",
            category=WorkerCategory.OPERAIO,
            employer=EmployerProfile(
                headcount=Headcount(20), subsector="legno", patron_saint_day=day
            ),
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
        return sum(amounts(result, "sunday_holiday"), Decimal(0))

    assert quota("01-18") - quota(None) == Decimal("63.07")


def test_first_year_leave_twelfths() -> None:
    """One January month earns 160/12 hours before the first anniversary."""
    result = _wood()
    (ferie,) = (
        balance
        for balance in result.leave_balances
        if balance.bucket is LeaveBucket.FERIE
    )
    assert ferie.accrued == Decimal(20) / 12


def test_discontinuous_overtime_after_fifty_hours() -> None:
    """Two hours over 50 earn 2 x 2,049.64 / 217.5 x 1.28 = EUR 24.12."""
    event = OvertimeEvent(
        date(2026, 1, 15),
        hours=Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(50),
    )
    options: WoodOptions = {
        "weekly_hours": WeeklyHours(Decimal(50)),
        "full_time_weekly_hours": WeeklyHours(Decimal(50)),
        "roles": frozenset({"discontinuo_legno"}),
    }
    assert _wood(event, **options).period_gross - _wood(
        **options
    ).period_gross == Decimal("24.12")


def test_resident_discontinuous_overtime_after_sixty_hours() -> None:
    """The employer's resident role pays two hours beyond 60 at 28%."""
    event = OvertimeEvent(
        date(2026, 1, 15),
        hours=Decimal(2),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(60),
    )
    options: WoodOptions = {
        "weekly_hours": WeeklyHours(Decimal(60)),
        "full_time_weekly_hours": WeeklyHours(Decimal(60)),
        "roles": frozenset({"discontinuo_legno_con_alloggio"}),
    }
    assert _wood(event, **options).period_gross - _wood(
        **options
    ).period_gross == Decimal("24.12")


def test_normal_pay_includes_individual_element() -> None:
    """The factual hourly overtime base increases by EUR 174 / 174 x 1.28."""
    event = OvertimeEvent(
        date(2026, 1, 15),
        hours=Decimal(1),
        kind=OvertimeKind.WEEKDAY,
        weekly_hours_before=Decimal(45),
    )

    def increase(elements: tuple[IndividualElement, ...]) -> Decimal:
        return (
            _wood(event, individual_elements=elements).period_gross
            - _wood(individual_elements=elements).period_gross
        )

    assert increase((
        IndividualElement("factual_allowance", Decimal(174)),
    )) - increase(()) == Decimal("1.28")


def test_two_day_overnight_work_premium() -> None:
    """Overnight EUR 12.61 plus eight hourly premiums at 15%, EUR 11.31."""

    def daily(hours: Decimal) -> Decimal:
        result = _run(
            _trip(mission_days=2, mission_day=2, overnight=True, worked_hours=hours),
            ccnl=(_ID, "D"),
        )
        (decision,) = (
            item for item in result.decisions if item.capability == "travel_allowance"
        )
        value = decision.inputs["daily_amount"]
        assert isinstance(value, Decimal)
        return value

    assert daily(Decimal(0)) == Decimal("12.61")
    assert daily(Decimal(8)) == Decimal("23.92")


def test_employer_measured_home_tariff() -> None:
    """The employer's measured tariff drives both direct and substitute pay."""

    def pay(tariff: int) -> Decimal:
        result = _wood(
            roles=frozenset({"lavorante_a_domicilio"}),
            facts=PeriodFacts(
                home_work=HomeWorkFacts(Decimal(tariff)), presence_days=15
            ),
        )
        substitute = [
            item.amount for item in result.pay_items if "home_work" in item.item_id
        ]
        assert substitute[0] == Decimal(tariff) * Decimal("0.22")
        return result.period_gross

    assert pay(2000) - pay(1000) == Decimal("1240.00")
