"""Signed agricultural staff CCNL, arts. 9, 20, 21 and 31, PDF pp. 15, 27, 34."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SecondLevelAgreement,
    SecondLevelElement,
)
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
)

pytestmark = pytest.mark.census("impiegati-tecnici-agricoli")


def run(
    level: str,
    *events: HolidayWorkEvent | OvertimeEvent,
    territorial: bool = False,
    cashier: bool = False,
    exit_day: int | None = None,
) -> PeriodResult:
    """Run March for a worker hired in January, optionally ending in probation.

    Returns:
        The calculated monthly period.
    """
    employer = EmployerProfile(
        headcount=Headcount(20),
        second_level_elements=(
            SecondLevelElement(
                code="integrativo",
                monthly=Decimal(100),
                agreement=SecondLevelAgreement.TERRITORIAL,
                valid_from=date(2026, 1, 1),
            ),
        )
        if territorial
        else (),
    )
    result = calculate_period(
        PeriodCalculationRequest(
            employer=employer,
            period_id=PeriodId(year=2026, month=3),
            payment_date=date(2026, 3, 27),
            ccnl_id="impiegati-tecnici-agricoli",
            level_code=level,
            category=WorkerCategory.QUADRO
            if level == "1Q"
            else WorkerCategory.IMPIEGATO,
            opening_state=PeriodState.zero(),
            roles=frozenset({"cassiere"}) if cashier else frozenset(),
            employment_period=EmploymentPeriod(
                date(2026, 1, 1),
                date(2026, 3, exit_day) if exit_day else None,
                probation_until=date(2026, 6, 30) if exit_day else None,
            ),
            events=events,
        ),
        repo=bundled_repository(),
        resolver=bundled_policies(),
    )
    assert isinstance(result, PeriodResult)
    return result


@pytest.mark.parametrize(
    ("kind", "expected"),
    [(HolidayWorkKind.SUNDAY, "28.81"), (HolidayWorkKind.NIGHT_SUNDAY, "37.45")],
)
def test_ordinary_sunday_only_premium(kind: HolidayWorkKind, expected: str) -> None:
    """Art. 21, p. 27: 1217.23 / 169 * 8 * 50% = 28.81; at 65% = 37.45."""
    result = run("6", HolidayWorkEvent(date(2026, 3, 8), hours=Decimal(8), kind=kind))
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal(expected)


@pytest.mark.parametrize(
    ("level", "territorial", "expected"), [("1Q", False, "13.76"), ("6", True, "10.13")]
)
def test_art_31_hourly_base(level: str, territorial: bool, expected: str) -> None:
    """Art. 31, p. 34: Q: 1788.38/169*1.30=13.76, not 14.53.

    Level 6: (1217.23+100)/169*1.30=10.13, not 9.36 without territory.
    """
    result = run(
        level, OvertimeEvent(date(2026, 3, 12), Decimal(1)), territorial=territorial
    )
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal(expected)


def test_cashier_allowance_is_not_in_hourly_base() -> None:
    """Arts. 31 and 36, pp. 34, 37: 1217.23/169*1.30=9.36.

    Including the 45 EUR cashier risk payment would instead yield 9.71.
    """
    result = run("6", OvertimeEvent(date(2026, 3, 12), Decimal(1)), cashier=True)
    assert sum(
        (i.amount for i in result.pay_items if "_evt0" in i.item_id), Decimal(0)
    ) == Decimal("9.36")


def test_probation_pays_the_entire_exit_month() -> None:
    """Art. 9, p. 15: exit on 10 March pays EUR 1217.23.

    Without the clause, eight payable days / 26 * 1217.23 = EUR 374.53.
    Ratei remain due.
    """
    result = run("6", exit_day=10)
    assert sum(
        (i.amount for i in result.pay_items if i.kind == "base_salary_earning"),
        Decimal(0),
    ) == Decimal("1217.23")
