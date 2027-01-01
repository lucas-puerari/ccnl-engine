"""The integration under an employer share, on ordinary days and holidays.

A day of 65.10, a share of 28%: 18.228, 18.23.  On a covered holiday the
employer owes at least the target of the day less the INPS indemnity.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.sickness.day.rules import SickDayKind, SickDaySegment
from italian_payroll_engine.sickness.pay.share.rules import share_integration

if TYPE_CHECKING:
    from italian_payroll_engine.sickness.day.models import SickPayRules

_HOLIDAY = date(2026, 11, 4)
_DAY = Decimal("65.10")
_WHOLE = SimpleNamespace(rate=Decimal(1), gross_basis=True)


def _due(
    rates: tuple[str, str],
    insurer: str,
    *,
    share: str | None = "0.28",
    holiday: SimpleNamespace | None = _WHOLE,
    covered: bool = True,
) -> Decimal | None:
    segment = SickDaySegment(
        first=_HOLIDAY,
        last=_HOLIDAY,
        first_index=4,
        kind=SickDayKind.INDEMNIFIED,
        inps_rate=Decimal(rates[0]),
        worker_rate=Decimal(rates[1]),
    )
    rules = SimpleNamespace(
        ccnl=SimpleNamespace(
            employer_share=None if share is None else Decimal(share), holiday=holiday
        ),
        holidays=frozenset({_HOLIDAY} if covered else ()),
        indemnity_additions=None,
    )
    return share_integration(
        segment, cast("SickPayRules", rules), _DAY, Decimal(insurer)
    )


@pytest.mark.parametrize(
    ("rates", "insurer", "share", "due"),
    [
        # INPS 80%: the share is worth more than the 3.99 the day lacks.
        (("0.8", "1.08"), "61.11", "0.28", "18.23"),
        # INPS 50%: 65.10 - 38.19.
        (("0.5", "1"), "38.19", "0.28", "26.91"),
        # A higher INPS base: the share, not the 50% the rates leave.
        (("0.5", "1"), "55.10", "0.28", "18.23"),
        # INPS denies the illness: the whole day.
        (("0", "1"), "0", "0", "65.10"),
        # The recognition is not stated: no share, the day alone.
        (("0.8", "1"), "61.11", "0", "3.99"),
        # A day INPS already passes, without a share.
        (("0.8", "1"), "70.00", "0", "0.00"),
        # No more than the worker rate of the day: 65.10 x 0.8 - 10.
        (("0.8", "0.8"), "10.00", "0.28", "42.08"),
    ],
    ids=[
        "share",
        "target",
        "high-base",
        "denied",
        "not-stated",
        "above-the-day",
        "rate-of-the-day",
    ],
)
def test_a_covered_holiday_reaches_its_target(
    rates: tuple[str, str], insurer: str, share: str, due: str
) -> None:
    """The higher of the share and what the day lacks over INPS."""
    assert _due(rates, insurer, share=share) == Decimal(due)


def test_the_target_is_the_rate_of_the_clause() -> None:
    """A clause of 90%: 65.10 x 0.9 = 58.59, less the 10.00 of INPS."""
    ninety = SimpleNamespace(rate=Decimal("0.9"), gross_basis=True)
    assert _due(("0.8", "1.08"), "10.00", holiday=ninety) == Decimal("48.59")


@pytest.mark.parametrize(
    ("holiday", "covered"),
    [
        (_WHOLE, False),
        (None, True),
        (SimpleNamespace(rate=Decimal(1), gross_basis=False), True),
    ],
    ids=["ordinary-day", "no-clause", "net-basis"],
)
def test_the_other_days_have_the_share_alone(
    holiday: SimpleNamespace | None, *, covered: bool
) -> None:
    """Art. 250 c. 3: the share makes up no INPS shortfall."""
    due = _due(("0.8", "1.08"), "10.00", holiday=holiday, covered=covered)
    assert due == Decimal("18.23")


def test_a_ccnl_without_a_share_has_none() -> None:
    """The integration to a target is computed elsewhere."""
    assert _due(("0.5", "1"), "38.19", share=None) is None
