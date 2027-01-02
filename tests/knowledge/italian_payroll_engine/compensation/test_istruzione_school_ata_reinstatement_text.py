"""ATA CIA and salary in the latest signed school pay tables; reinstatement."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import PeriodFacts
from italian_payroll_engine.compensation.individual.inputs import IndividualElement
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours, WorkerCategory
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.variable_pay.arrears.inputs import ArrearsEvent
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
    gross_before_public_tfr,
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
    """Art. 28(4) p. 43: February owes EUR 1,514.59 + 88.80 - 700 = 903.39.

    The employer reconciles fixed salary and CIA with prior pay, excluding
    presence allowances and overtime for time out of service. A salary-only
    award from a wholly unpaid month is EUR 1,514.59.
    """
    unpaid = commercio_run(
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
        (p.amount for p in unpaid.pay_items if p.item_id.endswith("_evt0")),
        Decimal(0),
    ) == Decimal("1514.59")

    result = commercio_run(
        ArrearsEvent(
            date(2026, 3, 10),
            Decimal("903.39"),
            reference_period=PeriodId(2026, 2),
        ),
        ccnl_id=_ID,
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=EmploymentPeriod(date(2018, 1, 1)),
    )
    assert sum(
        (p.amount for p in result.pay_items if p.kind == "contract_renewal_arrears"),
        Decimal(0),
    ) == Decimal("903.39")


def test_qualifying_school_overseas_iis_offset() -> None:
    """Art. 76 minute p. 69: March domestic gross less historic EUR 120."""
    period = EmploymentPeriod(date(2026, 1, 1))
    domestic = commercio_run(
        ccnl_id=_ID, level_code="COLLABORATORE_SCOLASTICO", employment_period=period
    )
    overseas = commercio_run(
        ccnl_id=_ID,
        level_code="COLLABORATORE_SCOLASTICO",
        employment_period=period,
        facts=PeriodFacts(foreign_service=True, foreign_iis_monthly=Decimal(120)),
    )
    assert gross_before_public_tfr(domestic) == Decimal("1603.39")
    assert gross_before_public_tfr(overseas) == Decimal("1483.39")
    assert overseas.contribution_breakdown == domestic.contribution_breakdown
    assert amounts(overseas, "tfr_") == amounts(domestic, "tfr_")


def test_school_transferred_ata_retains_non_absorbable_iis_difference() -> None:
    """Art. 76(6) p. 69 keeps a confirmed EUR 40 difference above current pay."""
    period = EmploymentPeriod(date(2001, 1, 1))
    standard = commercio_run(
        ccnl_id=_ID, level_code="ASSISTENTE", employment_period=period
    )
    protected = commercio_run(
        ccnl_id=_ID,
        level_code="ASSISTENTE",
        employment_period=period,
        individual_elements=(
            IndividualElement("protected_iis", Decimal(40), absorbable=False),
        ),
    )
    assert gross_before_public_tfr(protected) - gross_before_public_tfr(standard) == 40
    assert [
        item.amount for item in protected.pay_items if "protected_iis" in item.item_id
    ] == [Decimal(40)]
