"""Marittimi, personale di terra, art. 10: Sundays and the quadri.

Section 15, PDF p. 12.  C. 11: work on a Sunday or a holiday gives a
compensatory rest and "un importo pari al 50% della quota oraria di
retribuzione - senza maggiorazione - per ogni ora"; past the 8th hour, the
festive overtime.  C. 6 counts Sunday work as festive, 50% in c. 7.  C. 13: the
overtime of the "quadro" (7th level) is absorbed in the yearly pay; c. 14: on a
Sunday or a holiday the quadro has "il solo riposo compensativo".

Level IV, March 2026, 1,940.49 a month over 173: 11.2167 an hour.  Eight Sunday
hours at 50% 44.87; the ninth, 11.2167 x 1.50 = 16.83.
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
from italian_payroll_engine.working_time.inputs import (
    HolidayWorkEvent,
    HolidayWorkKind,
    OvertimeEvent,
    OvertimeKind,
)

pytestmark = pytest.mark.census("marittimi-industria-armatoriale")

_DAY = {
    OvertimeKind.SUNDAY: date(2026, 3, 8),
    OvertimeKind.NIGHT_SUNDAY: date(2026, 3, 8),
}


def _run(level: str, event: OvertimeEvent | HolidayWorkEvent) -> list[Decimal]:
    quadro = level in {"VII", "VIIQ"}
    result = calculate_period(
        PeriodCalculationRequest(
            employer=EmployerProfile(headcount=Headcount(20)),
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="marittimi-industria-armatoriale",
            level_code=level,
            category=WorkerCategory.QUADRO if quadro else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            employment_period=EmploymentPeriod(date(2025, 1, 1), None),
            events=(event,),
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")]


def _paid(level: str, kind: OvertimeKind) -> list[Decimal]:
    day = _DAY.get(kind, date(2026, 3, 12))
    return _run(level, OvertimeEvent(day, Decimal(4), kind=kind))


@pytest.mark.parametrize(
    "kind",
    [
        OvertimeKind.WEEKDAY,
        OvertimeKind.SATURDAY,
        OvertimeKind.SUNDAY,
        OvertimeKind.HOLIDAY,
        OvertimeKind.NIGHT,
        OvertimeKind.NIGHT_HOLIDAY,
    ],
    ids=["weekday", "saturday", "sunday", "holiday", "night", "night_holiday"],
)
@pytest.mark.parametrize("level", ["VII", "VIIQ"])
def test_a_quadro_takes_no_overtime_pay(level: str, kind: OvertimeKind) -> None:
    """C. 13, both codes of the 7th level."""
    assert _paid(level, kind) == [Decimal("0.00")]


@pytest.mark.parametrize(
    ("level", "kind", "paid"),
    [
        ("IV", HolidayWorkKind.SUNDAY, "44.87"),
        ("IV", HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "44.87"),
        ("VIIQ", HolidayWorkKind.SUNDAY, "0.00"),
        ("VIIQ", HolidayWorkKind.HOLIDAY_COMPENSATORY_REST, "0.00"),
    ],
    ids=["level-four-sunday", "level-four-holiday", "quadro-sunday", "quadro-holiday"],
)
def test_eight_hours_on_a_sunday_or_a_holiday(
    level: str, kind: HolidayWorkKind, paid: str
) -> None:
    """Half the hourly quota with the rest of c. 11; the rest alone for a quadro."""
    event = HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(8), kind=kind)

    assert _run(level, event) == [Decimal(paid)]


@pytest.mark.parametrize(
    ("kind", "paid"),
    [(OvertimeKind.SUNDAY, "16.83"), (OvertimeKind.NIGHT_SUNDAY, "17.95")],
    ids=["day", "night"],
)
def test_the_ninth_sunday_hour_is_festive_overtime(
    kind: OvertimeKind, paid: str
) -> None:
    """50% by day and 60% at night, not the 30% and 50% of a weekday."""
    event = OvertimeEvent(date(2026, 3, 8), Decimal(1), kind=kind)

    assert _run("IV", event) == [Decimal(paid)]
