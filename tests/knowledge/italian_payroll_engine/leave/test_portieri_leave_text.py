"""Portieri Confedilizia, arts. 81 and 84: ferie, permits and what is left.

Agreement of 30 October 2025, PDF pp. 57-58.  Art. 81: "il periodo annuale di
ferie è stabilito in 26 giorni lavorativi"; for the profiles B "che non
prestano attività in tutti i giorni della settimana [...] in 30 giorni di
calendario"; c. 6, at the end of the employment "un'indennità pari alla
retribuzione globale di fatto dovuta per le giornate di ferie non ancora
godute".  Art. 84 c. 2: permits of 60 hours (A), 20 (B), 28 (C and D); c. 3, in
proportion for a part time; c. 6: "I permessi non fruiti entro l'anno di
maturazione decadranno e saranno pagati con la retribuzione oraria [...] Con
l'accordo delle parti, è ammesso il cumulo dei permessi".

An A3 with two scatti has 1,359.32 + 20.00 = 1,379.32 a month: 53.05 a day (26)
and 7.0734 an hour (195).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import PeriodState, WeeklyHours
from italian_payroll_engine.leave.balance.models import LeaveAccount, LeaveBalance
from tests.knowledge.italian_payroll_engine.portieri_cases import ended, item, month

pytestmark = pytest.mark.census("portieri-fabbricati-confedilizia")

_FERIE, _ROL = LeaveBucket.FERIE, LeaveBucket.ROL


def _accrued(level: str, **worker: object) -> dict[LeaveBucket, Decimal]:
    result = month(level, 4, **worker)  # type: ignore[arg-type]
    return {b.bucket: round(b.accrued, 4) for b in result.leave_balances}


@pytest.mark.parametrize(
    ("level", "permits"),
    [("A3", "5.0000"), ("B1", "1.6667"), ("C4", "2.3333"), ("D1", "2.3333")],
)
def test_a_month_of_ferie_and_permits(level: str, permits: str) -> None:
    """26 / 12 = 2.1667 days; 60, 20 and 28 hours over 12 months."""
    accrued = _accrued(level)

    assert accrued[_FERIE] == Decimal("2.1667")
    assert accrued[_ROL] == Decimal(permits)


@pytest.mark.parametrize(("level", "days"), [("B1", "2.5000"), ("C4", "2.1667")])
def test_the_ferie_of_a_shorter_week(level: str, days: str) -> None:
    """30 / 12 = 2.5 for a B who works five days; a C keeps the 26."""
    assert _accrued(level, full_time_week_days=5)[_FERIE] == Decimal(days)


def test_the_permits_of_a_half_time() -> None:
    """28 / 12 x 20 / 40 = 1.1667 hours."""
    accrued = _accrued(
        "C4",
        weekly_hours=WeeklyHours(Decimal(20)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )

    assert accrued[_ROL] == Decimal("1.1667")


@pytest.mark.parametrize(
    ("level", "on", "week", "ferie", "permits"),
    [
        ("A3", date(2026, 4, 15), 6, "57.47", "35.37"),
        ("A2", date(2026, 4, 30), 6, "105.04", "30.30"),
        ("B1", date(2026, 4, 30), 6, "129.48", "14.97"),
        ("B1", date(2026, 4, 30), 5, "129.48", "14.97"),
    ],
    ids=["half-april", "divisor-208", "b-six-days", "b-five-days"],
)
def test_what_is_left_at_the_end(
    level: str, on: date, week: int, ferie: str, permits: str
) -> None:
    """The days and the hours of April alone are left.

    - A3 on the 15th: 26 / 12 x 15 / 30 = 1.0833 days at 53.05 are 57.47; half
      the month counts whole for the permits, 5 hours at 7.0734 are 35.37.
    - A2, 1,260.42: 2.1667 days at 48.4777 are 105.04; 5 hours at 1,260.42 / 208.
    - B1, 1,553.70: 2.1667 / 26 and 2.5 / 30 are both a twelfth of the month,
      129.48; 1.6667 hours at 1,553.70 / 173 are 14.97.
    """
    result = month(
        level, on.month, full_time_week_days=week, employment_period=ended(on)
    )

    assert item(result, "leave_ferie") == Decimal(ferie)
    assert item(result, "leave_rol") == Decimal(permits)


def _with_left(year: int, hours: int) -> PeriodState:
    """Return the state of a worker with ``hours`` of permit of ``year`` left.

    Returns:
        The zero state with one balance, held in twelfths of an hour.
    """
    zero = PeriodState.zero()
    balance = LeaveBalance(_ROL, year, Decimal(hours * 12), Decimal(0))
    return replace(zero, accrual=replace(zero.accrual, leave=LeaveAccount((balance,))))


@pytest.mark.parametrize(
    ("year", "carries", "paid"),
    [
        (2026, None, "106.10"),
        (2026, False, "106.10"),
        (2026, True, None),
        (2025, True, "70.73"),
    ],
    ids=["unstated", "not-carried", "carried", "carried-from-2025"],
)
def test_the_permits_left_in_december(
    year: int, carries: bool | None, paid: str | None
) -> None:
    """Ten hours left and the 5 of December: 15 x 7.0734 = 106.10.

    With the agreement of the parties those of 2026 wait for 2027, and the ten
    of 2025 are paid by now: 70.73.
    """
    result = month("A3", 12, opening=_with_left(year, 10), carries=carries)

    assert item(result, "leave_rol") == (None if paid is None else Decimal(paid))


def test_the_permits_are_not_paid_before_december() -> None:
    """In November the ten hours of the year before are still there."""
    result = month("A3", 11, opening=_with_left(2025, 10), carries=True)

    assert item(result, "leave_rol") is None
