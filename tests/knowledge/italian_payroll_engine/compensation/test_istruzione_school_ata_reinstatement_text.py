"""ATA CIA and salary in the latest signed school pay tables; reinstatement."""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    march_run,
)

pytestmark = pytest.mark.census("istruzione-ricerca-aran")
_ID = "istruzione-ricerca-aran"


def test_ata_half_time_tabellare() -> None:
    """Art. 58 c. 10 p. 59; 2026 A2 p. 15: 20,260.00 / 12 / 2 = 844.17."""
    result = commercio_run(
        ccnl_id=_ID,
        level_code="ASSISTENTE",
        month=3,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    # March 2026 A2 p. 15: 20,260.00 / 12 / 2 = 844.17.
    assert amounts(result, "base_salary") == [Decimal("844.17")]


def test_return_to_original_ata_qualification() -> None:
    """Art. 61 p. 61: restored collaborator earns 18,175.08 / 12 = 1,514.59.

    2026 A2 p. 15, versus assistant 20,260.00 / 12 = 1,688.33.
    The assignment to the original qualification is a caller fact.
    """
    restored = march_run(_ID, "COLLABORATORE_SCOLASTICO", WorkerCategory.OPERAIO)
    promoted = march_run(_ID, "ASSISTENTE", WorkerCategory.IMPIEGATO)
    assert amounts(restored, "base_salary") == [Decimal("1514.59")]
    assert amounts(promoted, "base_salary") == [Decimal("1688.33")]


def test_reinstatement_salary_arrears_from_court_and_past_period() -> None:
    """Art. 28 c. 4 p. 43: one 2026 collaborator month owes EUR 1,514.59.

    The employer states which dismissed months were unpaid; no presence
    allowance or overtime for the month out of service is added.
    """
    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal("1514.59"),
            reference_period=PeriodId(2026, 2),
        ),
        ccnl_id=_ID,
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=EmploymentPeriod(date(2018, 1, 1)),
    )
    assert sum(
        (p.amount for p in result.pay_items if p.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal("1514.59")
