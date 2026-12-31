"""2014 signed CCNL arts. 45, 45 bis and 47, PDF pp. 42-45."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from italian_payroll_engine.seniority.earned.models import EarnedIncrements
from italian_payroll_engine.seniority.inputs import (
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.balance.models import PeriodState
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_WOOD = EmployerProfile(headcount=Headcount(10), subsector="legno")
_STONE = EmployerProfile(headcount=Headcount(10), subsector="lapidei")


def test_f_level_excludes_periodic_increases() -> None:
    """Art. 45 p. 42: after three biennia F still receives EUR 0."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="F",
        employer=_WOOD,
        category=WorkerCategory.OPERAIO,
    )
    assert amounts(result, "seniority_") == []


@pytest.mark.parametrize(
    ("hired", "january"),
    [(date(2024, 1, 1), [Decimal("14.30")]), (date(2024, 1, 15), [])],
    ids=["ends-in-december", "ends-in-january"],
)
def test_biennium_begins_to_pay_in_following_month(
    hired: date, january: list[Decimal]
) -> None:
    """Art. 45 p. 42: from the month after the one the two years end in.

    Hired on 1 January 2024 they end on 31 December 2025, on 15 January on
    14 January 2026: both have EUR 14.30 in February, only the first in January.
    """

    def step(month: int) -> list[Decimal]:
        """Return the monthly seniority pay of the worker.

        Returns:
            The euro seniority items.
        """
        result = commercio_run(
            month=month,
            ccnl_id=_ID,
            level_code="D",
            employer=_WOOD,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(hired),
        )
        return amounts(result, "seniority_")

    assert step(1) == january
    assert step(2) == [Decimal("14.30")]


def test_legacy_office_frozen_twelve_steps() -> None:
    """Art. 45 pp. 43-44: twelve attested steps including 1980 carryover."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="D",
        employer=_WOOD,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(1970, 1, 1)),
        seniority=SeniorityFact(
            672,
            date(2026, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            earned=EarnedIncrements(12, Decimal(120)),
        ),
    )
    # 120 attested (including any pre-1980 EUR 2.06 per step) + EUR 5.
    assert amounts(result, "seniority_") == [Decimal("125.00")]


def test_operaio_to_impiegato_has_five_not_twelve_increments() -> None:
    """Art. 45 p. 44: an office worker after an operaio passage caps at five."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="D",
        employer=_WOOD,
        category=WorkerCategory.IMPIEGATO,
        employment_period=EmploymentPeriod(date(2014, 1, 1)),
        seniority=SeniorityFact(
            144,
            date(2026, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            operaio_months=60,
        ),
    )
    # Five x 9.296 = 46.48, plus the 2025 maxed-step EUR 5.
    assert amounts(result, "seniority_") == [Decimal("51.48")]


def test_promotion_reprices_stone_steps() -> None:
    """Art. 45 bis p. 44: two prior steps at level 4 become EUR 26.52."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="4",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact(
            50,
            date(2026, 3, 1),
            SenioritySource.EMPLOYER_RECORDS,
            promotion=SeniorityPromotion(date(2025, 12, 1), "5"),
        ),
    )
    assert amounts(result, "seniority_") == [Decimal("26.52")]


def test_stone_1995_frozen_amount_is_attested() -> None:
    """Art. 45 bis p. 44: EUR 40 of three frozen steps plus a new one of 12.75.

    The three steps cover the 72 months of 1 January 2024; the fourth two
    years end on 31 December 2025.
    """
    result = commercio_run(
        ccnl_id=_ID,
        level_code="5",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        seniority=SeniorityFact(
            72,
            date(2024, 1, 1),
            SenioritySource.EMPLOYER_RECORDS,
            earned=EarnedIncrements(3, Decimal(40)),
        ),
    )
    assert amounts(result, "seniority_") == [Decimal("52.75")]


def test_justified_absence_preserves_christmas_accrual() -> None:
    """Art. 47 p. 45: the justified June suspension retains its twelfth."""

    def wood_run(
        month: int,
        *events: AbsenceEvent,
        opening: PeriodState | None = None,
        extra: bool = False,
    ) -> PeriodResult:
        """Run the same hire with the stated absence or carried state.

        Returns:
            The calculated monthly pay.
        """
        return commercio_run(
            *events,
            month=month,
            run=PayrollRun.thirteenth(2026, 12) if extra else None,
            opening=opening,
            ccnl_id=_ID,
            level_code="D",
            employer=_WOOD,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 6, 1)),
        )

    event = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(160),
        end_date=date(2026, 6, 30),
        suspends_accrual=False,
    )
    paid = wood_run(12, opening=wood_run(6, event).closing_state, extra=True)
    ordinary = wood_run(12, opening=wood_run(6).closing_state, extra=True)
    assert paid.period_gross == ordinary.period_gross == Decimal("976.91")


@pytest.mark.parametrize(
    ("hire_day", "expected"),
    [(16, "136.64"), (17, "0.00")],
)
def test_wood_hire_fraction_strictly_more_than_fifteen_days(
    hire_day: int, expected: str
) -> None:
    """Art. 47 p. 45: January 16 gets a twelfth, January 17 none."""
    result = commercio_run(
        month=1,
        run=PayrollRun.thirteenth(2026, 1),
        ccnl_id=_ID,
        level_code="D",
        employer=_WOOD,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, hire_day)),
    )
    assert result.period_gross == Decimal(expected)


def test_confirmed_probation_counts_in_christmas_twelfths() -> None:
    """Art. 47 p. 45: the first three probation months count on confirmation."""
    result = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_ID,
        level_code="D",
        employer=_WOOD,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(
            date(2026, 1, 1), probation_until=date(2026, 3, 31)
        ),
    )
    assert result.period_gross == Decimal("1674.71")


def test_wood_exit_pays_served_twelfths() -> None:
    """Art. 47 p. 45: the June 16 exit receives six of twelve months."""
    result = commercio_run(
        month=6,
        ccnl_id=_ID,
        level_code="D",
        employer=_WOOD,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 16)),
    )
    assert any(
        item.amount == Decimal("819.86") and "thirteenth" in item.item_id
        for item in result.pay_items
    )
