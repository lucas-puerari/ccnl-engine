"""A promotion inside a month: each level for its days, one month in all.

Commercio Confcommercio, promoted from level 5 to level 4 on Thursday 16
July 2026 (Art. 118: the new level from the promotion).  The CCNL daily
quota is a twenty-sixth of Monday to Saturday: July 2026 has 27 such days,
13 before the 16th and 14 from it, so the month pays 13/27 of level 5 and
14/27 of level 4, each component rounded apart:

- paga base 1,136.07 x 13/27 = 547.00 and 1,257.46 x 14/27 = 652.02;
- contingenza/EDR 521.94 x 13/27 = 251.30 and 524.22 x 14/27 = 271.82;
- terzo elemento 2.07 x 13/27 = 1.00 and 2.07 x 14/27 = 1.07.

No text says how the month is split: the run reports the engine limitation
``mid_month_level_change``.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine import InvalidInputError
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.change.rules import (
    MonthSegment,
    month_change,
    segment_shares,
)
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SeniorityPromotion,
    SenioritySource,
)
from italian_payroll_engine.run.models import RunKind
from italian_payroll_engine.run.types import PeriodId
from tests.integration.italian_payroll_engine.period.degraded import (
    DEGRADED,
    without_daily_quota,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
_SENIORITY = SeniorityFact(24, date(2026, 1, 1), SenioritySource.PAYSLIP)


def _request(
    day: date, ccnl: str, *, hired: date = date(2025, 1, 1)
) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            month_segments=(),
            seniority=replace(_SENIORITY, promotion=SeniorityPromotion(day, "5")),
            period_id=PeriodId(year=day.year, month=day.month),
            employment_period=EmploymentPeriod(hired),
            level_code="4",
            roles=None,
            category=None,
            weekly_rest_day=Weekday.SUNDAY,
        ),
    )


@pytest.mark.parametrize(
    ("ccnl", "day", "hired", "share"),
    [
        # by_26: 14 of the 27 Mondays to Saturdays of July 2026.
        ("commercio-confcommercio", date(2026, 7, 16), date(2025, 1, 1), "14/27"),
        # Hired on Monday 6 July: 14 of the 23 payable days employed.
        ("commercio-confcommercio", date(2026, 7, 16), date(2026, 7, 6), "14/23"),
        # by_30, February 2026: the 15th to the end runs to day 30.
        ("funzioni-centrali-aran", date(2026, 2, 15), date(2025, 1, 1), "16/30"),
    ],
)
def test_the_share_is_the_payable_days_from_the_promotion(
    ccnl: str, day: date, hired: date, share: str
) -> None:
    """Both stretches make one month of the employed days."""
    request = _request(day, ccnl, hired=hired)
    change = month_change(request, _loaded(ccnl), RunKind.REGULAR)
    numerator, denominator = share.split("/")

    assert change is not None
    assert change.share == Decimal(numerator) / Decimal(denominator)
    assert month_change(request, load_ccnl(ccnl), RunKind.THIRTEENTH) is None


def test_a_promotion_on_the_first_or_in_another_month_splits_nothing() -> None:
    """1 July, or a promotion of June read by the July run."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert month_change(_request(date(2026, 7, 1), ""), ccnl, RunKind.REGULAR) is None
    june = _request(date(2026, 6, 16), "")
    july = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{**vars(june), "period_id": PeriodId(year=2026, month=7)}),
    )
    assert month_change(july, ccnl, RunKind.REGULAR) is None


@pytest.mark.parametrize(
    ("ccnl", "reason"),
    [
        (DEGRADED, "no daily quota"),
        ("edilizia-ance", "by the hour"),
    ],
)
def test_a_month_the_ccnl_cannot_split_is_rejected(ccnl: str, reason: str) -> None:
    """No daily quota for the absences, or a category paid by the hour."""
    request = _request(date(2026, 7, 16), ccnl)
    with pytest.raises(InvalidInputError, match=reason):
        month_change(request, _loaded(ccnl), RunKind.REGULAR)


def test_a_month_without_a_payable_day_is_rejected() -> None:
    """Employed only on Sunday 26 July: no twenty-sixth to share."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(**{
            **vars(_request(date(2026, 7, 16), "")),
            "employment_period": EmploymentPeriod(date(2026, 7, 26), date(2026, 7, 26)),
        }),
    )
    with pytest.raises(InvalidInputError, match="no payable day"):
        month_change(request, load_ccnl("commercio-confcommercio"), RunKind.REGULAR)


def _loaded(ccnl_id: str) -> CCNL:
    """Return the bundled CCNL, without its daily quota when it is degraded.

    Returns:
        The CCNL with slug ``ccnl_id``.
    """
    ccnl = load_ccnl(ccnl_id)
    return without_daily_quota(ccnl) if ccnl_id == DEGRADED else ccnl


def test_segments_of_a_month_without_a_payable_day_are_rejected() -> None:
    """Employed only on Sunday 26 July: no stretch has a day to share."""
    request = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(
            period_id=PeriodId(year=2026, month=7),
            employment_period=EmploymentPeriod(date(2026, 7, 26), date(2026, 7, 26)),
            month_segments=(MonthSegment(date(2026, 7, 26), "4"),),
            weekly_rest_day=Weekday.SUNDAY,
        ),
    )
    with pytest.raises(InvalidInputError, match="no payable day"):
        segment_shares(request, load_ccnl("commercio-confcommercio"))
