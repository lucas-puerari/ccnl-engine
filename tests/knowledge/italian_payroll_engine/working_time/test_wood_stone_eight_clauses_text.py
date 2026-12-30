"""Worked 2014 wood and stone clauses on pages 30 to 32."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.events import LeaveBucket, OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import EmploymentPeriod, LeaveBalance, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _gross(sector: str, level: str, *events: OvertimeEvent) -> Decimal:
    """Return the gross for a stated sector and its worked hours.

    Returns:
        The period gross wage.
    """
    return commercio_run(
        *events,
        ccnl_id=_ID,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector=sector),
        level_code=level,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1)),
    ).period_gross


def test_early_wood_office_probation_pays_only_service() -> None:
    """Art. 25 p. 30: an A dismissal in month two stops pay on day ten."""
    result = commercio_run(
        ccnl_id=_ID,
        month=3,
        employer=EmployerProfile(headcount=Headcount(20), subsector="legno"),
        level_code="A",
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(
            date(2026, 2, 1),
            date(2026, 3, 10),
            probation_until=date(2026, 7, 31),
            ended_by=TerminationCause.DISMISSAL,
        ),
    )
    # Eight payable days: 2079.31 / 26 * 8 = 639.79. Art. 47 p. 45 gives the
    # thirteenth to "il lavoratore non in prova": none is due here.
    base = next(
        item.amount for item in result.pay_items if item.kind == "base_salary_earning"
    )
    assert base == result.period_gross == Decimal("639.79")


def test_stone_weekday_holiday_counts_toward_forty_hours() -> None:
    """Art. 27 bis p. 31: 32 worked plus eight festive hours reach 40."""
    event = OvertimeEvent(date(2026, 1, 8), Decimal(1), weekly_hours_before=Decimal(40))
    assert _gross("lapidei", "5", event) - _gross("lapidei", "5") == Decimal("12.64")


def test_stone_unused_rol_paid_in_january() -> None:
    """Art. 27 bis p. 31: 16 hours at factual pay of 1746.96 / 174."""
    result = commercio_run(
        ccnl_id=_ID,
        month=1,
        employer=EmployerProfile(headcount=Headcount(20), subsector="lapidei"),
        level_code="5",
        category=WorkerCategory.OPERAIO,
        opening=fresh_tax_year(
            2026,
            leave_balances=(
                LeaveBalance(LeaveBucket.ROL, 2025, Decimal(16) * 12, Decimal(0)),
            ),
        ),
    )
    assert amounts(result, "leave_") == [Decimal("160.64")]


@pytest.mark.parametrize(
    ("kind", "rate", "expected"),
    [
        (OvertimeKind.NIGHT, Decimal("1.50"), Decimal("14.14")),
        (OvertimeKind.HOLIDAY, Decimal("1.50"), Decimal("14.14")),
        (OvertimeKind.NIGHT_HOLIDAY, Decimal("1.60"), Decimal("15.08")),
    ],
    ids=["night", "holiday", "night-holiday"],
)
def test_wood_combined_overtime_rates(
    kind: OvertimeKind, rate: Decimal, expected: Decimal
) -> None:
    """Art. 29 p. 32: the three combined premiums replace separate ones."""
    event = OvertimeEvent(date(2026, 1, 6), Decimal(1), kind=kind)
    assert (Decimal("1639.71") / 174 * rate).quantize(Decimal("0.01")) == expected
    assert _gross("legno", "D", event) - _gross("legno", "D") == expected
