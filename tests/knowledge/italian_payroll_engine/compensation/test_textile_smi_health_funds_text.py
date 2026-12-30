"""SMI art. 80, signed 2022 PDF p. 88 and renewal PDF pp. 24-25.

From January 2026 the employer pays EUR 18 a month to Sanimoda,
up from EUR 15, and EUR 2 separately for LTC, each for 12 months.
An eligible worker need not state an elective fund enrolment.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import NoPensionFund, Permanent, WeeklyHours
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def test_ordinary_month_pays_both_employer_shares() -> None:
    """18.00 x 10% = 1.80 and 2.00 x 10% = 0.20 for LTC.

    Employer cost is 2580.79 + 1.80 + 0.20 = 2582.79. Net stays 1586.85.
    """
    result = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=3)
    items = {
        i.item_id: i.amount
        for i in result.pay_items
        if i.item_id.startswith("sanimoda")
    }
    assert items == {
        "sanimoda_2026-03-regular_er": Decimal("18.00"),
        "sanimoda_2026-03-regular_solidarity": Decimal("1.80"),
        "sanimoda_ltc_2026-03-regular_er": Decimal("2.00"),
        "sanimoda_ltc_2026-03-regular_solidarity": Decimal("0.20"),
    }
    assert result.period_employer_cost == Decimal("2582.79")
    assert result.period_net == Decimal("1586.85")


def test_health_increase_starts_on_january_first_2026() -> None:
    """The signed 2022 EUR 15 ceases as the renewal's EUR 18 starts."""
    funds = load_ccnl("tessile-smi").parameters.health_funds
    fund = next(f for f in funds if f.code == "sanimoda")
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employer.monthly.value_at(date(2025, 12, 31)) == Decimal("15.00")
    assert fund.employer.monthly.value_at(date(2026, 1, 1)) == Decimal("18.00")


def test_ltc_was_already_due_in_a_2023_month() -> None:
    """The LTC contribution already applied in March 2023.

    2022 Protocol 12 p. 197: EUR 2 per month from 1 January 2023;
    renewal p. 25 confirms the existing cover, not a new start date.
    """
    fund = next(
        f
        for f in load_ccnl("tessile-smi").parameters.health_funds
        if f.code == "sanimoda_ltc"
    )
    assert fund.employer is not None
    assert fund.employer.monthly is not None
    assert fund.employer.monthly.value_at(date(2023, 3, 1)) == Decimal("2.00")
    assert fund.employer.monthly.value_at(date(2024, 11, 11)) == Decimal("2.00")


def test_fund_share_is_not_reduced_for_half_time() -> None:
    """The text fixes EUR 18 and EUR 2 per addetto, not a percent of ERN."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=new_hire(2026),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        weekly_hours=WeeklyHours(Decimal(20)),
    )
    result = regular_period(employment=worker, year=2026, month=3)
    assert [
        i.amount
        for i in result.pay_items
        if i.item_id.endswith("regular_er") and "sanimoda" in i.item_id
    ] == [Decimal("18.00"), Decimal("2.00")]
