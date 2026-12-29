"""2014 signed CCNL art. 48 p. 46 and art. 48 bis pp. 46-47.

Wood D January 2026 minimum EUR 1,639.71: 20% of a 26th = EUR 12.61;
a long overnight assignment pays 15% of a 26th = EUR 9.46. Stone 5
minimum EUR 1,718.71: 20% of a 26th = EUR 13.22 per day.
"""

from decimal import Decimal

import pytest

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.period.results import PeriodResult
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_daily_share import (
    _trip,
)
from tests.mutation.italian_payroll_engine.variable_pay.travel.test_handlers import _run

pytestmark = pytest.mark.census("legno-lapidei-artigianato-confartigianato")
_ID = "legno-lapidei-artigianato-confartigianato"


def _daily(level: str, **changes: object) -> Decimal:
    result = _run(_trip(**changes), ccnl=(_ID, level))
    (decision,) = (d for d in result.decisions if d.capability == "travel_allowance")
    value = decision.inputs["daily_amount"]
    assert isinstance(value, Decimal)
    return value


def test_wood_overnight_daily_allowance() -> None:
    """Art. 48(B): 1,639.71 / 26 x 20%, rounded to cents."""
    assert _daily("D") == Decimal("12.61")


def test_wood_long_overnight_daily_allowance() -> None:
    """Art. 48(B): after one month the 20% falls to 15%."""
    assert _daily("D", mission_over_month=True) == Decimal("9.46")


def test_wood_day_trip_worked_hours() -> None:
    """Art. 48(A): eight worked hours at 15% x 1,639.71 / 174."""
    assert _daily("D", overnight=False, worked_hours=Decimal(8)) == Decimal("11.31")


def test_wood_installation_firm_has_no_day_trip_work_premium() -> None:
    """Art. 48(A) p. 46: caller excludes external-installation work hours.

    At EUR 1,639.71 / 174 x 15% for eight hours an ordinary firm
    pays EUR 11.31; an installation firm supplies zero eligible hours.
    """
    assert _daily("D", overnight=False, worked_hours=Decimal(8)) == Decimal("11.31")
    assert _daily(
        "D", overnight=False, worked_hours=Decimal(0), travel_hours=Decimal(0)
    ) == Decimal(0)


def test_stone_overnight_daily_allowance() -> None:
    """Art. 48 bis: after 24 hours, 1,718.71 / 26 x 20%."""
    assert _daily("5", mission_hours=Decimal(25)) == Decimal("13.22")


def test_stone_exactly_24_hours_has_no_discomfort_allowance() -> None:
    """Art. 48 bis p. 47: only a mission exceeding 24 hours pays the 20%."""
    assert _daily("5", mission_hours=Decimal(24), travel_hours=Decimal(0)) == Decimal(0)
    assert _daily("5", mission_hours=Decimal(25), travel_hours=Decimal(0)) == Decimal(
        "13.22"
    )


def test_stone_travel_hours_are_tfr_pay_but_the_daily_allowance_is_not() -> None:
    """Art. 48 bis: only the 20% allowance is excluded from TFR.

    'Ore di viaggio ... 100% della paga globale di fatto' are pay;
    'Tale indennità' is the excluded inconvenience allowance. One hour
    = EUR 1718.71 / 174 = EUR 9.88; /13.5 = EUR 0.73 accrual.
    """
    ccnl = (_ID, "5")
    trip = {"days": 1, "tfr_base": None, "mission_hours": Decimal(25)}
    without = _run(_trip(**trip, travel_hours=Decimal(0)), ccnl=ccnl)
    with_hour = _run(_trip(**trip, travel_hours=Decimal(1)), ccnl=ccnl)

    def tfr(result: PeriodResult) -> Decimal:
        return sum(
            (
                entry.amount
                for entry in result.ledger_entries
                if entry.account == AccountKind.TFR_ACCRUAL
            ),
            Decimal(0),
        )

    assert tfr(with_hour) - tfr(without) == Decimal("0.73")
