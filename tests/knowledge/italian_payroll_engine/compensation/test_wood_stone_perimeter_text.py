"""2014 signed CCNL stone art. 47 bis p. 45 and wood art. 48(B) p. 46."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"
_WOOD = EmployerProfile(headcount=Headcount(10), subsector="legno")
_STONE = EmployerProfile(headcount=Headcount(10), subsector="lapidei")


def test_stone_justified_absence_keeps_christmas_twelfth() -> None:
    """An employer-attested justified June absence does not remove June's twelfth."""
    regular = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        ccnl_id=_ID,
        level_code="5",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    absence = AbsenceEvent(
        date(2026, 6, 1),
        Decimal(160),
        end_date=date(2026, 6, 30),
        suspends_accrual=False,
    )
    june = commercio_run(
        absence,
        month=6,
        ccnl_id=_ID,
        level_code="5",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    paid = commercio_run(
        month=12,
        run=PayrollRun.thirteenth(2026, 12),
        opening=june.closing_state,
        ccnl_id=_ID,
        level_code="5",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 6, 1)),
    )
    assert paid.period_gross == regular.period_gross == Decimal("1028.25")


def test_stone_exit_counts_served_months() -> None:
    """January through June 16 earns six twelfths of EUR 1,718.71."""
    result = commercio_run(
        month=6,
        ccnl_id=_ID,
        level_code="5",
        employer=_STONE,
        category=WorkerCategory.OPERAIO,
        employment_period=EmploymentPeriod(date(2026, 1, 1), date(2026, 6, 16)),
    )
    assert any(
        "thirteenth" in item.item_id and item.amount == Decimal("859.36")
        for item in result.pay_items
    )


def test_wood_three_day_home_visit_retains_wages() -> None:
    """The attested three-day home visit pays 3 x 1639.71 / 26 = EUR 189.20."""

    def run(reason: str | None) -> Decimal:
        """Return the absence deduction with the employer's classification.

        Returns:
            The euro amount deducted from normal wages.
        """
        event = AbsenceEvent(
            date(2026, 3, 10),
            Decimal(24),
            end_date=date(2026, 3, 12),
            working_days=3,
            reason=reason,
            suspends_accrual=False,
        )
        result = commercio_run(
            event,
            month=3,
            ccnl_id=_ID,
            level_code="D",
            employer=_WOOD,
            category=WorkerCategory.OPERAIO,
            employment_period=EmploymentPeriod(date(2026, 1, 1)),
        )
        return next(
            item.amount for item in result.pay_items if item.item_id.endswith("evt0")
        )

    assert run(None) == Decimal("189.20")
    assert run("wood_mission_home_visit") == Decimal("0.00")
