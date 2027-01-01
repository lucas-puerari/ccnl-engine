"""The worker's share of an indemnified day, and a CCNL rate below INPS.

INPS at 50%, an employer share of 28%: 78% on an ordinary day; a target of the
day of 100% raises it to the whole; at an INPS rate of 80% the two make 108%,
above the target.  A half pay is below the INPS 66.66%: the worker keeps the
indemnity, and the top-up is measured on the half pay.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.sickness.cumulation.rules import CcnlDay, SicknessWorker
from italian_payroll_engine.sickness.day.models import SickPayRules
from italian_payroll_engine.sickness.day.worker.rules import (
    part_lost,
    rate_below_inps,
    training_waiting_rate,
    worker_rate,
)
from italian_payroll_engine.sickness.event.models import YearBandPay
from italian_payroll_engine.sickness.indemnity.loaders import load_sick_pay_rates
from italian_payroll_engine.sickness.integration.models import SicknessRules

_ZERO = Decimal(0)
_HALF = Decimal("0.5")
_INPS = Decimal("0.6666")
_ONE = Decimal(1)
_SHARE = Decimal("0.28")


@pytest.mark.parametrize(
    ("rate", "elapsed", "expected"),
    [(None, 11, _ONE), (_HALF, None, _ONE), (_HALF, 11, _HALF), (_HALF, 12, _ONE)],
)
def test_first_training_year_waiting_rate(
    rate: Decimal | None, elapsed: int | None, expected: Decimal
) -> None:
    """The option uses training progress and preserves the ordinary fallback."""
    ccnl = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        first_training_year_waiting_rate=rate,
    )
    worker = SicknessWorker(
        apprentice=True, programme_months=36, training_months_elapsed=elapsed
    )
    rules = SickPayRules(load_sick_pay_rates(), True, ccnl, worker)
    assert training_waiting_rate(rules, _ONE) == expected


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


def _day(rate: Decimal, *, uncovered_only: bool = False) -> CcnlDay:
    return CcnlDay(False, rate, _ONE, uncovered_only)


@pytest.mark.parametrize(
    ("day", "worker", "expected"),
    [
        (_day(_HALF), _INPS, _HALF),
        (_day(_ZERO), _INPS, _ZERO),
        (_day(_INPS), _INPS, None),
        (_day(_ONE), _ONE, None),
        (_day(_HALF), Decimal("0.7"), None),
        (_day(_ONE, uncovered_only=True), _INPS, _ZERO),
    ],
    ids=["half", "none", "the-inps-one", "full", "with-a-stay", "uncovered-only"],
)
def test_the_rate_below_the_indemnity(
    day: CcnlDay, worker: Decimal, expected: Decimal | None
) -> None:
    """Only a CCNL rate under the INPS one is kept apart."""
    assert rate_below_inps(day, worker, _INPS) == expected


@pytest.mark.parametrize(
    ("follows", "whole", "hospital", "holiday", "lost"),
    [
        (True, False, True, False, True),
        (True, False, True, True, False),
        (False, False, True, False, False),
        (True, True, True, False, False),
        (True, True, False, False, True),
    ],
    ids=["follows", "holiday", "topped-up", "stay-in-full", "no-stay"],
)
def test_who_bears_the_cut_of_inps_in_a_stay(
    follows: bool, whole: bool, hospital: bool, holiday: bool, lost: bool
) -> None:
    """The worker, unless the clause pays the stay in full (ANASTE art. 62)."""
    pay = YearBandPay(
        first_days=20, first_rate=Decimal("0.90"), waiting_days=21, year_days=180
    )
    sick = SicknessRules(
        carenza_integration_rate=_ONE,
        full_pay_integration_rate=_ONE,
        integration_follows_indemnity=follows,
        event_pay=pay if whole else None,
    )

    assert part_lost(sick, hospital=hospital, holiday=holiday) is lost
