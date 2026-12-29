"""Signed ABI Art. 60 c. 13, page 155: full sick months and ferie."""

from __future__ import annotations

import calendar
from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.events import LeaveBucket, SicknessEpisode
from italian_payroll_engine.inputs import EmploymentPeriod
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("bancari-abi")


@pytest.mark.parametrize(
    ("last_month", "partial_month", "days", "euros"),
    [
        (6, None, Decimal(10), Decimal("990.29")),
        (7, None, Decimal(10), Decimal("990.29")),
        (7, 7, Decimal(20) * 7 / 12, Decimal("1155.34")),
        (12, None, Decimal(0), Decimal("0.00")),
        (12, 12, Decimal(20) * 7 / 12, Decimal("1155.34")),
    ],
)
def test_sickness_months(
    last_month: int, partial_month: int | None, days: Decimal, euros: Decimal
) -> None:
    """Six: 6 * 20/12 = 10 days; seven full: 10, not 11.6667.

    Seventh ending 30 July is not whole: 7 * 20/12 days. Twelve whole
    months: the first six credited 10 days are taken back in December;
    ending 30 December instead retains those ten days plus December's twelfth.
    At EUR 2742.34 monthly, 20/12 days have a 13/360 value EUR 165.05;
    six protected months are EUR 990.29 at the unrounded daily basis;
    a partial seventh yields EUR 1155.34, a full year EUR 0.00.
    """
    opening = None
    for month in range(1, last_month + 1):
        last = 30 if month == partial_month else calendar.monthrange(2026, month)[1]
        episode = SicknessEpisode(
            f"sick-{month}", date(2026, month, 1), date(2026, month, last)
        )
        result = commercio_run(
            episode,
            ccnl_id="bancari-abi",
            level_code="3A1",
            month=month,
            employment_period=EmploymentPeriod(date(2025, 1, 1)),
            opening=opening,
        )
        opening = result.closing_state
    balance = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert balance.accrued == days
    assert (balance.accrued * Decimal("2742.34") * 13 / 360).quantize(
        Decimal("0.01")
    ) == euros


def test_sickness_six_months() -> None:
    """The census case retains ten days, worth EUR 990.29 at 3A1."""
    test_sickness_months(6, None, Decimal(10), Decimal("990.29"))


def test_unknown_earlier_sickness_is_not_guessed() -> None:
    """An imported July history known only since June does not invent six months."""
    opening = PeriodState.zero()
    opening = replace(
        opening,
        accrual=replace(opening.accrual, sickness_known_from=date(2026, 6, 1)),
    )
    result = commercio_run(
        SicknessEpisode("july", date(2026, 7, 1), date(2026, 7, 31)),
        ccnl_id="bancari-abi",
        level_code="3A1",
        month=7,
        opening=opening,
    )
    balance = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert balance.accrued == Decimal(22) / 12
    assert any(
        issue.code == "leave_sickness_history_unknown" and not issue.blocks
        for issue in result.issues
    )


def test_other_agreement_keeps_sick_leave_credit() -> None:
    """A whole sick March still earns the ordinary 26/12 days in Commercio."""
    result = commercio_run(
        SicknessEpisode("march", date(2026, 3, 1), date(2026, 3, 31))
    )
    balance = next(b for b in result.leave_balances if b.bucket is LeaveBucket.FERIE)
    assert balance.accrued == Decimal(26) / 12
