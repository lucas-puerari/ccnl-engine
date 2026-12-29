"""Ferie and paid permits of Unionmeccanica-Confapi.

CCNL of 3 July 2017.  Art. 33 (p. 106): four weeks, one day more past ten
years, one week more past eighteen; 'la frazione superiore a 15 giorni' is a
month.  Art. 21 (p. 91): 72 + 32 = 104 hours of permits, 8 more in ten sectors.
Art. 22 (p. 93): 8 more to who works fifteen shifts a week or more or on
Saturdays, Sundays and at night; what is not taken goes 24 months in an hours
account and is then paid at the pay in force.  Art. 24 (p. 95), steel: 48 hours
of rest on top (our reading; without it 104), 8 of the shifts paid with the
thirteenth.  Renewal of 4 June 2026 (p. 18): 4 hours more in 2027 and 2028 in
the units of 50 workers.

An hour is 2,285.84 / 173 = 13.212948, a day of eight, of permits
or of ferie, 105.70.  The accruals are in twelfths
of the year: those of a month are the hours or the days of a year.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.leave.balance.models import LeaveBalance
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.confapi_cases import run
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import paid

pytestmark = pytest.mark.census("metalmeccanico-confapi")


@pytest.mark.parametrize(
    ("hired", "days"),
    [
        pytest.param(date(2024, 9, 1), 20, id="four-weeks"),
        pytest.param(date(2015, 9, 1), 21, id="past-ten-years"),
        pytest.param(date(2007, 9, 1), 25, id="past-eighteen-years"),
        pytest.param(date(2026, 9, 15), 20, id="sixteen-days"),
        pytest.param(date(2026, 9, 16), 0, id="fifteen-days"),
    ],
)
def test_the_ferie_of_a_year(hired: date, days: int) -> None:
    """The days of a year, or none for a month of fifteen days or fewer."""
    balances = run(9, hired=hired).closing_state.accrual.leave.balances
    (ferie,) = (b for b in balances if b.bucket is LeaveBucket.FERIE)
    assert ferie.accrued_twelfths == days


@pytest.mark.parametrize(
    ("subsector", "shifts", "role", "year", "hours"),
    [
        pytest.param(None, None, None, 2026, 104, id="general"),
        pytest.param("aeronautics", None, None, 2026, 112, id="special-sector"),
        pytest.param(
            "automotive",
            None,
            "production_maintenance_area",
            2026,
            112,
            id="automotive-production",
        ),
        pytest.param("automotive", None, None, 2026, 104, id="automotive-offices"),
        pytest.param("general", True, None, 2026, 112, id="fifteen-shifts"),
        pytest.param("steel", True, None, 2026, 152, id="steel"),
        pytest.param(None, None, "production_unit_50", 2026, 104, id="unit-of-50-2026"),
        pytest.param(None, None, "production_unit_50", 2027, 108, id="unit-of-50-2027"),
    ],
)
def test_the_permits_of_a_year(
    subsector: str | None, shifts: bool | None, role: str | None, year: int, hours: int
) -> None:
    """The hours of a year, of which a month is a twelfth."""
    result = run(
        9,
        year=year,
        subsector=subsector,
        qualifying_shifts=shifts,
        roles=frozenset({role} if role else ()),
    )
    balances = result.closing_state.accrual.leave.balances
    (permits,) = (b for b in balances if b.bucket is LeaveBucket.ROL)
    assert permits.accrued_twelfths == hours


@pytest.mark.parametrize(
    ("month", "year", "amount"),
    [
        pytest.param(12, 2024, "132.13", id="2024-in-december"),
        pytest.param(11, 2024, "0", id="2024-in-november"),
        pytest.param(12, 2025, "0", id="2025-in-december"),
    ],
)
def test_the_permits_left_are_paid_after_two_years(
    month: int, year: int, amount: str
) -> None:
    """Ten hours of the 104, at the pay of December 2026 and not before."""
    left = LeaveBalance(LeaveBucket.ROL, year, Decimal(1248), Decimal(1128))
    result = run(month, leave=(left,))
    assert paid(result, f"leave_rol_2026-{month}-regular") == Decimal(amount)


@pytest.mark.parametrize(
    ("subsector", "shifts", "amount"),
    [
        pytest.param("steel", True, "105.70", id="steel"),
        pytest.param("steel", False, "0", id="steel-no-shifts"),
        pytest.param("general", True, "0", id="other-shifts"),
    ],
)
def test_the_hours_of_the_steel_shifts_with_the_thirteenth(
    subsector: str, shifts: bool, amount: str
) -> None:
    """Art. 24: eight hours of pay, 105.70."""
    result = run(12, thirteenth=True, subsector=subsector, qualifying_shifts=shifts)
    owed = paid(result, "permit_monetised_2026-12-thirteenth")
    assert owed == Decimal(amount)


def test_what_is_left_at_the_end() -> None:
    """31 August: ten days of ferie and forty hours of permits left of July.

    With August, (120 + 20) / 12 = 11.67 days of 105.70 and (480 + 104) / 12 =
    48.67 hours: 1,233.21 and 643.03.
    """
    left = (
        LeaveBalance(LeaveBucket.FERIE, 2026, Decimal(240), Decimal(120)),
        LeaveBalance(LeaveBucket.ROL, 2026, Decimal(960), Decimal(480)),
    )
    result = run(8, ended=date(2026, 8, 31), leave=left)
    assert paid(result, "leave_ferie_2026-08-regular") == Decimal("1233.21")
    assert paid(result, "leave_rol_2026-08-regular") == Decimal("643.03")


@pytest.mark.parametrize(
    ("month", "amount"),
    [
        pytest.param(1, "36.29", id="two-in-january"),
        pytest.param(4, "18.15", id="one-in-april"),
        pytest.param(9, "0", id="none-in-september"),
    ],
)
def test_the_hour_and_twenty_of_the_operai_of_2008(month: int, amount: str) -> None:
    """Art. 32 (p. 105): 1h20 for each holiday to who was an operaio by 2008.

    Hired in 2005, five scatti: 2,195.87 + 148.20 + 10.33 = 2,354.40, over 173
    is 13.609249; two holidays 2 x 4/3 = 36.29, one 18.15.
    """
    result = run(
        month, roles=frozenset({"former_legal_operaio"}), hired=date(2005, 1, 1)
    )
    code = f"former_operaio_holidays_2026-{month:02}-regular"
    assert paid(result, code) == Decimal(amount)
