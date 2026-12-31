"""The sick days of a month count at most one monthly pay, rounded once.

A monthly pay of 2211.43 EUR divided by 26 days: 9 days are worth
2211.43 x 9 / 26 = 765.495, 765.50 rounded half up; 17 days 2211.43 x 17 /
26 = 1445.935, 1445.94.  Rounded apart they deduct 2211.44, one cent more
than the month; rounded once on the 26 days counted, the second band is
worth 2211.43 - 765.50 = 1445.93.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.handlers import (
    EpisodePay,
)
from italian_payroll_engine.sickness.pay.month.rules import month_quota, within_month

_CHAIN = MonthlyPayChain(base=Decimal("2211.43"), seniority=Decimal(0), allowances=())
_DIVISOR = Decimal(26)


def _segment(first: int, last: int, kind: SickDayKind) -> SickDaySegment:
    return SickDaySegment(
        first=date(2026, 7, first),
        last=date(2026, 7, last),
        first_index=first,
        kind=kind,
        inps_rate=Decimal(0),
        worker_rate=Decimal(1),
    )


def test_bands_rounded_apart_exceed_the_month() -> None:
    """9 and 17 days of 26, each rounded half up, add up to 2211.44."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    seventeen = month_quota(_CHAIN, Decimal(17), _DIVISOR)
    assert (nine, seventeen) == (Decimal("765.50"), Decimal("1445.94"))
    assert nine + seventeen == Decimal("2211.44")


def test_bands_rounded_once_add_up_to_the_month() -> None:
    """The 17 days are the 26 counted less the 9 before: 1445.93."""
    nine = month_quota(_CHAIN, Decimal(9), _DIVISOR)
    month = month_quota(_CHAIN, _DIVISOR, _DIVISOR)
    assert month == Decimal("2211.43")
    assert month - nine == Decimal("1445.93")


@pytest.mark.parametrize(
    ("units", "counted", "kept"),
    [
        # 13 days already counted by an earlier episode leave 13 of 26.
        ((3, 11), 13, (3, 10)),
        # Days past the comporto are deducted too: they spend the month.
        ((9, 17), 20, (6, 0)),
        ((5, 4, 18), 10, (5, 4, 7)),
    ],
)
def test_units_past_the_month_are_dropped(
    units: tuple[int, ...], counted: int, kept: tuple[int, ...]
) -> None:
    """The units of a month never pass its divisor, in day order."""
    assert within_month(
        tuple(map(Decimal, units)), Decimal(counted), _DIVISOR
    ) == tuple(map(Decimal, kept))


def test_the_quota_adds_the_seniority_to_the_base() -> None:
    """13 of 26 days of 2000.00 base and 100.00 seniority: 1000.00 + 50.00."""
    chain = MonthlyPayChain(
        base=Decimal("2000.00"), seniority=Decimal("100.00"), allowances=()
    )
    assert month_quota(chain, Decimal(13), _DIVISOR) == Decimal("1050.00")


def test_the_units_of_a_kind_sum_its_segments_only() -> None:
    """Carenza and the two indemnified segments are counted apart."""
    pay = EpisodePay(
        segments=(
            _segment(1, 3, SickDayKind.CARENZA),
            _segment(4, 20, SickDayKind.INDEMNIFIED),
            _segment(21, 25, SickDayKind.INDEMNIFIED),
        ),
        units=(Decimal(3), Decimal(14), Decimal(5)),
    )
    assert pay.units_of(SickDayKind.CARENZA) == Decimal(3)
    assert pay.units_of(SickDayKind.INDEMNIFIED) == Decimal(19)
    none = pay.units_of(SickDayKind.BEYOND_COMPORTO)
    assert (none, type(none)) == (Decimal(0), Decimal)
