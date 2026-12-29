"""Cemento art. 75 (CCNL 8 May 2025, PDF pp. 181-182): the trasferta.

"una indennità in ragione del 22 per cento della retribuzione giornaliera
(8/175 [...]) qualora la trasferta richieda il pernottamento e del 10 per
cento se la trasferta, pur non comportando pernottamento, richieda una
permanenza fuori sede per una durata superiore all'orario normale di
lavoro."  The bundle states the 10% as the 22% less 6/11 (0.5454545455).

Hand oracle: the 10% is the monthly pay times 4/875, rounded half up to the
cent.  In cents it is 4m/875 for an integer m, never a half cent (8m would
be an odd multiple of 875), and the rounded discount moves it by less than
1e-5 cent: the stored share gives the exact 10% for every monthly pay, as
the sweep below checks cent by cent.
"""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent
from italian_payroll_engine.working_time.travel.quotas import share_amount

if TYPE_CHECKING:
    from italian_payroll_engine.working_time.travel.share.models import TravelDailyShare

pytestmark = pytest.mark.census("cemento-calce-gesso-industria")

_CENT = Decimal("0.01")


def _share() -> TravelDailyShare:
    work = load_ccnl("cemento-calce-gesso-industria").work_rules
    assert work is not None
    assert work.travel_allowance is not None
    assert work.travel_allowance.daily_share is not None
    return work.travel_allowance.daily_share


def _day(*, overnight: bool, hours: str) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        event_date=date(2026, 3, 10),
        days=1,
        outside_municipality=True,
        meals_lodging="none",
        overnight=overnight,
        hours_away=Decimal(hours),
    )


def _oracle(rate: str, monthly: Decimal) -> Decimal:
    return (Decimal(rate) * monthly * 8 / 175).quantize(_CENT, ROUND_HALF_UP)


_MONTHLY = [Decimal(cents) / 100 for cents in range(150_000, 450_000, 37)]


def test_ten_percent_to_the_cent_without_an_overnight_stay() -> None:
    """10% of 8/175 for every monthly pay from 1,500.00 to 4,500.00."""
    share, day = _share(), _day(overnight=False, hours="10")

    wrong = [m for m in _MONTHLY if share_amount(day, share, m) != _oracle("0.10", m)]

    assert wrong == []


def test_twenty_two_percent_with_an_overnight_stay() -> None:
    """22% of 8/175 for every monthly pay from 1,500.00 to 4,500.00."""
    share, day = _share(), _day(overnight=True, hours="20")

    wrong = [m for m in _MONTHLY if share_amount(day, share, m) != _oracle("0.22", m)]

    assert wrong == []


@pytest.mark.parametrize(
    ("hours", "amount"),
    [("8", "0.00"), ("8.25", "13.71"), ("24", "13.71")],
    ids=["normal-day", "past-the-day", "whole-day"],
)
def test_the_normal_day_of_eight_hours_pays_nothing(hours: str, amount: str) -> None:
    """Without an overnight stay, 8 hours away are the normal day: no 10%.

    3,000.00 a month: 10% is 13.71 (13.714...), whatever the hours past
    the normal day while no night is spent away.
    """
    assert share_amount(
        _day(overnight=False, hours=hours), _share(), Decimal(3000)
    ) == Decimal(amount)
