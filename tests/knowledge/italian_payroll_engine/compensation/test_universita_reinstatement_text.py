"""Reinstatement after acquittal: signed 2019-2021 agreement art. 28 c. 4, p. 41.

The 2026 monthly fixed table for the collaborator is EUR 2,132.25.
Two full months cost 2 * 2,132.25 = 4,264.50; with half paid
as suspension indemnity the settlement is 2,132.25. No overtime or
attendance-based allowance belongs to the days out of service.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.fact.inputs import WeeklyHours
from italian_payroll_engine.variable_pay.reinstatement.inputs import (
    ReinstatementBackpayEvent,
)
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("universita-aran")
_ID = "universita-aran"
_LEVEL = "COLLABORATORE"


def _two_months(paid: Decimal) -> Decimal:
    """Settle January and February 2026.

    Returns:
        The gross arrears posted for the two months.
    """
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2026, 1, 1),
            date(2026, 2, 28),
            already_paid=paid,
        ),
        ccnl_id=_ID,
        level_code=_LEVEL,
    )
    return sum(
        (
            item.amount
            for item in result.pay_items
            if item.kind == "contract_renewal_arrears"
        ),
        Decimal(0),
    )


def test_two_months() -> None:
    """Art. 28 c. 4 p. 41: 2 * EUR 2,132.25 = EUR 4,264.50."""
    assert _two_months(Decimal(0)) == Decimal("4264.50")


def test_two_months_half_time() -> None:
    """Art. 28 c. 4 p. 41: (1949.99 + 182.26) * 2 * 1/2 = 2132.25."""
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2026, 1, 1),
            date(2026, 2, 28),
            already_paid=Decimal(0),
        ),
        ccnl_id=_ID,
        level_code=_LEVEL,
        weekly_hours=WeeklyHours(Decimal(18)),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ] == [Decimal("1066.13"), Decimal("1066.12")]


def test_two_months_partly_paid() -> None:
    """Art. 28 c. 4 p. 41: 4,264.50 - 2,132.25 = 2,132.25."""
    assert _two_months(Decimal("2132.25")) == Decimal("2132.25")


def test_before_first_table_keeps_known_month() -> None:
    """Art. 28 c. 4 p. 41; 2024 tables B2 p. 54 and B3 p. 53.

    December 2023 has no table; January 2024 restores
    EUR 1,863.17 + EUR 182.26 = EUR 2,045.43, with a notice.
    """
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2023, 12, 1),
            date(2024, 1, 31),
            already_paid=Decimal(0),
        ),
        ccnl_id=_ID,
        level_code=_LEVEL,
    )
    assert [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ] == [Decimal("2045.43")]
    assert any(i.code == "reinstatement_table_unknown" for i in result.issues)


def test_unused_deductions_are_spent_once_across_months() -> None:
    """Art. 28 c. 4 p. 41: two 2025 months of EUR 2,088.84 each.

    At 23%, the total tax before deductions exceeds EUR 600; the
    EUR 600 declaration reduces the total tax by EUR 600, not EUR 1,200.
    """

    def tax(deductions: Decimal) -> Decimal:
        result = commercio_run(
            ReinstatementBackpayEvent(
                date(2026, 3, 10),
                date(2025, 1, 1),
                date(2025, 2, 28),
                already_paid=Decimal(0),
                separate_tax_rate=Decimal("0.23"),
                unused_deductions=deductions,
            ),
            ccnl_id=_ID,
            level_code=_LEVEL,
        )
        return sum(
            (
                d.amount
                for d in result.decisions
                if d.capability == "contract_renewal_arrears"
                and d.reason_code == "separate_taxation"
                and d.amount is not None
            ),
            Decimal(0),
        )

    assert tax(Decimal(0)) - tax(Decimal(600)) == Decimal(600)


def test_previous_year_separately_taxed() -> None:
    """Art. 28 c. 4 p. 41: 2025 table 1906.58 + 182.26 = 2088.84.

    January 2026 is 1949.99 + 182.26 = 2132.25; the 2025
    portion is taxed apart by the existing arrears event.
    """
    result = commercio_run(
        ReinstatementBackpayEvent(
            date(2026, 3, 10),
            date(2025, 12, 1),
            date(2026, 1, 31),
            already_paid=Decimal(0),
            separate_tax_rate=Decimal("0.23"),
            unused_deductions=Decimal(0),
        ),
        ccnl_id=_ID,
        level_code=_LEVEL,
    )
    arrears = [
        item.amount
        for item in result.pay_items
        if item.kind == "contract_renewal_arrears"
    ]
    assert arrears == [Decimal("2088.84"), Decimal("2132.25")]
    reasons = {decision.reason_code for decision in result.decisions}
    assert "separate_taxation" in reasons
    assert "ordinary_taxation" in reasons
