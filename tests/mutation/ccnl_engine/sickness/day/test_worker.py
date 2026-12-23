"""The worker's share of an indemnified day: INPS, employer share, target.

INPS at 50%, an employer share of 28%: 78% on an ordinary day; a target of the
day of 100% raises it to the whole; at an INPS rate of 80% the two make 108%,
above the target.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from ccnl_engine.sickness.cumulation.rules import CcnlDay
from ccnl_engine.sickness.day.worker import worker_rate
from ccnl_engine.sickness.integration.models import SicknessRules

_ZERO = Decimal(0)
_ONE = Decimal(1)
_SHARE = Decimal("0.28")


@pytest.mark.parametrize(
    ("share", "target", "inps", "due"),
    [
        (_SHARE, _ZERO, "0.5", "0.78"),
        (_SHARE, _ONE, "0.5", "1"),
        (_SHARE, _ONE, "0.8", "1.08"),
        (_ZERO, _ZERO, "0.5", "0.5"),
        (None, _ZERO, "0.5", "0.5"),
        (None, _ONE, "0.5", "1"),
    ],
    ids=[
        "share",
        "share-below-target",
        "share-above-target",
        "zero-share",
        "no-target",
        "target",
    ],
)
def test_the_day_takes_the_higher_of_the_share_and_the_target(
    share: Decimal | None, target: Decimal, inps: str, due: str
) -> None:
    """The share adds to INPS; the target of the day is a floor."""
    sick = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ZERO,
        employer_share=share,
    )
    day = CcnlDay(beyond_comporto=False, rate=target, carenza_rate=_ONE)
    assert worker_rate(day, sick, Decimal(inps), True, _ZERO) == Decimal(due)


def test_no_share_on_a_day_inps_does_not_pay() -> None:
    """Past the days INPS pays the share goes, the target stays."""
    sick = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ZERO,
        employer_share=_SHARE,
    )
    plain = CcnlDay(beyond_comporto=False, rate=_ZERO, carenza_rate=_ONE)
    holiday = CcnlDay(beyond_comporto=False, rate=_ONE, carenza_rate=_ONE)
    assert worker_rate(plain, sick, _ZERO, False, _ZERO) == _ZERO
    assert worker_rate(holiday, sick, _ZERO, False, _ZERO) == _ONE
