"""A month with sick days that mature the four weeks of the law alone."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual
from italian_payroll_engine.leave.accrual.models import AccrualFacts, MonthService
from italian_payroll_engine.leave.accrual.rules import accrue_month
from italian_payroll_engine.leave.balance.models import LeaveAccount
from italian_payroll_engine.leave.models import LeaveRules
from italian_payroll_engine.leave.permit.models import PermitHours, PermitRules
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
)
from tests.knowledge.italian_payroll_engine.leave import (
    test_unimatica_sickness_past_comporto_text as text,
)

if TYPE_CHECKING:
    from collections.abc import Mapping

_FERIE, _ROL = LeaveBucket.FERIE, LeaveBucket.ROL
_WHOLE = MonthService(served=30, days=30, working=26)
_NONE = MonthService(served=0, days=30)


def _part(served: int, working: int, *, known: bool = True) -> MonthService:
    return MonthService(served=served, days=30, working=working, known=known)


def _credits(
    facts: Mapping[str, MonthService | int | None],
    credit: MonthCredit | None = None,
    annual: str = "27",
) -> dict[LeaveBucket, tuple[Decimal, bool]]:
    rules = LeaveRules(
        default_annual_days=Decimal(annual),
        ferie_accrual=FerieAccrual(month_credit=credit),
        permits=(
            PermitRules(
                bucket=_ROL,
                annual_hours=(PermitHours(hours=Decimal(24)),),
                month_credit=credit,
            ),
        ),
    )
    values = {"service": _WHOLE, "seniority_months": 24, **facts}
    month = AccrualFacts(year=2026, month=9, headcount=10, **values)  # type: ignore[arg-type]
    account = accrue_month(LeaveAccount(), rules, month)
    return {b.bucket: (round(b.accrued_twelfths, 4), b.exact) for b in account.balances}


@pytest.mark.parametrize(
    ("facts", "ferie", "exact"),
    [
        ({}, "27", True),
        ({"ferie_service": _WHOLE}, "27", True),
        ({"ferie_service": _NONE}, "20", True),
        ({"ferie_service": _NONE, "week_days": 6}, "24", True),
        ({"ferie_service": _part(28, 24)}, "20", False),
        ({"ferie_service": _part(30, 26, known=False)}, "27", False),
        ({"ferie_service": _NONE, "service": _NONE}, "0", False),
        ({"ferie_service": _NONE, "seniority_months": None}, "20", True),
    ],
    ids=[
        "no-such-day",
        "every-day-counts",
        "none-counts",
        "six-days",
        "a-part",
        "category-unknown",
        "not-served",
        "flat-days",
    ],
)
def test_the_ferie_keep_the_four_weeks(
    facts: dict[str, MonthService | int | None], ferie: str, exact: bool
) -> None:
    """20 days of a year, 24 on six days, and what is above on the days that count."""
    assert _credits(facts)[_FERIE] == (Decimal(ferie), exact)


def test_the_days_that_count_follow_the_month_rule() -> None:
    """13 of 26 working days: 20, and half of the 7 above."""
    for credit, ferie in (
        (MonthCredit.TWENTY_SIXTHS, "23.5"),
        (MonthCredit.MORE_THAN_HALF, "20"),
    ):
        found = _credits({"ferie_service": _part(15, 13)}, credit)
        assert found[_FERIE] == (Decimal(ferie), True)


def test_the_twenty_sixths_of_the_days_away_are_off_the_employment() -> None:
    """A month of 27 working days, one unpaid and 13 past the comporto.

    26 of 26 less one are 25/26; of the days above 13 of 26 are left: 27 - 13 = 14
    away, 12/26.
    """
    found = _credits(
        {
            "employment": _part(30, 27),
            "service": _part(29, 26),
            "ferie_service": _part(14, 13),
        },
        MonthCredit.TWENTY_SIXTHS,
    )
    twelfths = Decimal(20) * 25 / 26 + Decimal(7) * 12 / 26

    assert found[_FERIE] == (round(twelfths, 4), True)


def test_a_ccnl_below_the_four_weeks_adds_nothing() -> None:
    """18 days a year stay 18."""
    assert _credits({"ferie_service": _NONE}, annual="18")[_FERIE] == (
        Decimal(18),
        True,
    )


@pytest.mark.parametrize(
    ("facts", "hours", "exact"),
    [
        ({}, "24", True),
        ({"permit_service": _NONE}, "0", True),
        ({"permit_service": MonthService(served=0, days=30, known=False)}, "0", False),
        ({"permit_service": _part(28, 24)}, "0", False),
        ({"service": _NONE}, "0", False),
    ],
    ids=["no-such-day", "none", "unknown-absence", "a-part", "not-served"],
)
def test_the_permits_stop(
    facts: dict[str, MonthService | int | None], hours: str, exact: bool
) -> None:
    """A month without a day that counts is known to mature nothing."""
    assert _credits(facts)[_ROL] == (Decimal(hours), exact)


def test_the_runs_of_a_year() -> None:
    """The facts of the run, on the text of the clause."""
    text.test_what_a_year_matures(OPERAIO, frozenset(), 6, "26.25", 12)
    text.test_what_a_year_matures(IMPIEGATO, text._DISABLED, 5, "21.875", 9)
    text.test_the_ferie_left_at_the_end(OPERAIO, "2085.04")
