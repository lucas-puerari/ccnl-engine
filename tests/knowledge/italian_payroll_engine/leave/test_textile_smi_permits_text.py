"""SMI arts. 33 and 91: paid reduction and former-festivity hours.

Signed 2022 PDF pp. 50-52, 96; renewal PDF p. 12. Ordinary
five-day workers earn 56 ROL and 4 x 8 = 32 former-holiday hours.
The 5x8 rolling rest earns 64 ROL, or 72 after 50 nights; 6x6 earns 24 ROL
and 5 x 6 = 30 former-holiday hours. Ordinary squads earn 52 ROL,
or 60 if they worked at least 50 nights in the preceding year.
"""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    NoPensionFund,
    Permanent,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.seniority.builders import new_hire
from tests.knowledge.italian_payroll_engine.severance.builders import no_tfr_fund
from tests.knowledge.italian_payroll_engine.support import regular_period

pytestmark = pytest.mark.census("tessile-smi")


def _hours(
    *,
    week: int = 40,
    roles: frozenset[str] = frozenset(),
    category: WorkerCategory = WorkerCategory.OPERAIO,
) -> dict[LeaveBucket, Decimal]:
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        category=category,
        seniority=new_hire(2026),
        roles=roles,
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
    )
    if week != 40:
        worker = replace(
            worker,
            full_time_weekly_hours=WeeklyHours(Decimal(week)),
            full_time_week_days=6,
        )
    balances = regular_period(
        employment=worker, year=2026, month=3
    ).closing_state.accrual.leave.balances
    return {balance.bucket: balance.accrued_twelfths for balance in balances}


def test_abolished_holidays_accrue_by_working_week() -> None:
    """Four eight-hour or five six-hour abolished-holiday days, art. 91.2."""
    assert _hours()[LeaveBucket.EX_FESTIVITA] == Decimal(32)
    assert _hours(week=36)[LeaveBucket.EX_FESTIVITA] == Decimal(30)


def test_rolling_five_day_week_has_eight_extra_rol_hours() -> None:
    """T p. 51: 56 ordinary, 64 rotating, 64 + 8 = 72 after 50 nights.

    At level 3 each hour = 1853.17 / 173 = EUR 10.71 (rounded):
    56 x 1853.17 / 173 = EUR 599.87, 64 x = EUR 685.57,
    72 x = EUR 771.26; eight extra hours = EUR 85.70 (round at end).
    The caller declares whether the prior year reached 50 actual nights.
    """
    assert _hours()[LeaveBucket.ROL] == Decimal(56)
    assert _hours(roles=frozenset({"rolling_5x8"}))[LeaveBucket.ROL] == Decimal(64)
    assert _hours(roles=frozenset({"rolling_5x8_50_notti"}))[
        LeaveBucket.ROL
    ] == Decimal(72)


@pytest.mark.parametrize("category", [WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO])
def test_squads_earn_fifty_two_or_sixty_rol_hours(category: WorkerCategory) -> None:
    """Art. 33.1.1 p. 50: 52 hours, plus eight after 50 actual nights."""
    assert _hours(roles=frozenset({"squadre"}), category=category)[
        LeaveBucket.ROL
    ] == Decimal(52)
    assert _hours(roles=frozenset({"squadre_50_notti"}), category=category)[
        LeaveBucket.ROL
    ] == Decimal(60)


def test_six_by_six_has_twenty_four_rol_hours() -> None:
    """Art. 33.2.2: 36 full-time hours a week earns 24 ROL."""
    assert _hours(week=36)[LeaveBucket.ROL] == Decimal(24)


def test_no_national_rol_cashout_without_a_company_agreement() -> None:
    """Art. 33 p. 52: company-defined modalities, not automatic cash in December."""
    result = regular_period(ccnl_id="tessile-smi", level_code="3", year=2026, month=12)
    assert all("permit_monetised" not in i.item_id for i in result.pay_items)
    assert all(
        not (i.kind == "leave_settlement_item" and "rol" in i.item_id)
        for i in result.pay_items
    )


def test_six_by_six_retains_the_forty_hour_weekly_pay() -> None:
    """Art. 33.2.2: 36 actual hours retain the EUR 1,853.17 monthly ERN."""
    worker = Employment(
        ccnl_id="tessile-smi",
        level_code="3",
        seniority=new_hire(2026),
        roles=frozenset(),
        tfr_fund=no_tfr_fund(2026),
        tfr_treasury_fund=False,
        contract_type=Permanent(),
        pension_fund=NoPensionFund(),
        full_time_weekly_hours=WeeklyHours(Decimal(36)),
        full_time_week_days=6,
    )
    month = regular_period(employment=worker, year=2026, month=3)
    assert month.period_gross == Decimal("1853.17")
