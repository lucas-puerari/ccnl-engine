"""Logistica art. 23, the interruptions of the work of the operai (p. 45).

Read on the page image: the hours lost but kept at the disposal of the firm
and the first day of a suspension not warned in time take the whole pay; for
those warned in time "non sarà dovuta alcuna retribuzione"; the recovery is
"a salario normale" (c. 4).  June 2026, without the EDR of 2021:

- staff, level 3: 1,946.84 / 22 = 88.49 a day, 1,946.84 / 168 x 4 = 46.35;
- travelling, C3: 2,021.61 / 22 = 91.89 a day, 2,021.61 / 168 x 4 = 48.13.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, OvertimeEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

_STAFF = ("logistica-trasporto-confetra", "3")
_TRAVEL = ("logistica-trasporto-confetra-viaggiante", "C3")
_DAY = date(2026, 6, 10)


def _paid(worker: tuple[str, str], *events: AbsenceEvent | OvertimeEvent) -> Decimal:
    """Return the pay of the event of June 2026.

    Returns:
        The amount of the pay item of the event.
    """
    result = commercio_run(
        *events,
        month=6,
        ccnl_id=worker[0],
        level_code=worker[1],
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2025, 1, 1), None),
    )
    return next(i.amount for i in result.pay_items if i.item_id.endswith("evt0"))


def _warned(hours: int = 8, days: int | None = 1) -> AbsenceEvent:
    """Return the time the worker was warned of: a day, or hours without ``days``.

    Returns:
        The unpaid absence.
    """
    return AbsenceEvent(_DAY, Decimal(hours), working_days=days, no_pay_due=True)


def _recovery() -> OvertimeEvent:
    """Return four hours recovered in a later month, without a premium.

    Returns:
        The hours at the ordinary pay.
    """
    return OvertimeEvent(_DAY, Decimal(4), multiplier=Decimal(1))


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_hours_the_staff_is_warned_of() -> None:
    """Level 3: 88.49 off for a day."""
    assert _paid(_STAFF, _warned()) == Decimal("88.49")


@pytest.mark.census("logistica-trasporto-confetra")
def test_four_hours_the_staff_is_warned_of() -> None:
    """Level 3: 46.35 off, the same as their recovery."""
    assert _paid(_STAFF, _warned(4, None)) == Decimal("46.35")


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_recovery_of_the_staff() -> None:
    """Level 3: 46.35 for four hours."""
    assert _paid(_STAFF, _recovery()) == Decimal("46.35")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_hours_the_drivers_are_warned_of() -> None:
    """Level C3: 91.89 off for a day."""
    assert _paid(_TRAVEL, _warned()) == Decimal("91.89")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_four_hours_the_drivers_are_warned_of() -> None:
    """Level C3: 48.13 off, the same as their recovery."""
    assert _paid(_TRAVEL, _warned(4, None)) == Decimal("48.13")


@pytest.mark.census("logistica-trasporto-confetra-viaggiante")
def test_the_recovery_of_the_drivers() -> None:
    """Level C3: 48.13 for four hours."""
    assert _paid(_TRAVEL, _recovery()) == Decimal("48.13")
