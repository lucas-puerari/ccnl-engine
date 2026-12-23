"""A band that pays the maggiorazione alone, on its own hourly base.

Commercio arts. 129 and 149: a quadro has "il 30%" alone for the overtime of a
Sunday, on the normale retribuzione.  Divisor 168: 1512 of base salary and 168
of seniority are 10.00 an hour; a superminimo of 168 makes the hour 11.00.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from ccnl_engine.agreement.validity.rules import TimeSeries, ValidityPeriod
from ccnl_engine.catalog.loaders import load_ccnl
from ccnl_engine.compensation.element.types import MonthlyPayChain
from ccnl_engine.compensation.models import Allowance
from ccnl_engine.event.facade import OvertimeEvent, OvertimeKind
from ccnl_engine.working_time.hourly.policies import HourlyTerms
from ccnl_engine.working_time.overtime.hourly import hourly_paid
from ccnl_engine.working_time.overtime.policies import (
    CCNLOvertimeBands,
    resolve_overtime_rate,
)

_COMMERCIO = load_ccnl("commercio-confcommercio")
_SUPERMINIMO = Allowance(
    code="superminimo",
    description="superminimo",
    monthly=TimeSeries(
        periods=(
            ValidityPeriod(valid_from=date.min, valid_until=None, value=Decimal(168)),
        )
    ),
    individual=True,
)


@pytest.mark.parametrize("superminimo", [False, True])
@pytest.mark.parametrize(
    ("level", "kind", "without", "with_it"),
    [
        ("Q", OvertimeKind.SUNDAY, "12.00", "12.00"),
        ("Q", OvertimeKind.WEEKDAY, "0.00", "0.00"),
        ("Q", OvertimeKind.HOLIDAY, "52.00", "56.00"),
        ("1", OvertimeKind.SUNDAY, "52.00", "56.00"),
    ],
)
def test_the_individual_pay_is_in_the_hour_and_not_in_the_premium(
    level: str, kind: OvertimeKind, without: str, with_it: str, *, superminimo: bool
) -> None:
    """Four hours: 4 x 30% x 10.00 = 12.00 alone, plus 4 x 11.00 with the hour."""
    chain = MonthlyPayChain(
        base=Decimal(1512),
        seniority=Decimal(168),
        allowances=((_SUPERMINIMO, Decimal(168)),) if superminimo else (),
    )
    event = OvertimeEvent(date(2026, 3, 8), Decimal(4), None, None, kind)
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(_COMMERCIO, 2026, level))

    _, (decision,) = hourly_paid(
        event, rate, HourlyTerms(ccnl=_COMMERCIO, chain=chain, level_code=level)
    )

    assert decision.amount == Decimal(with_it if superminimo else without)


@pytest.mark.parametrize(
    ("ccnl_id", "level", "paid"),
    [
        ("dmo-federdistribuzione", "IV", "12.00"),
        ("chimica-affini-pmi-unionchimica", "H", "13.44"),
    ],
)
def test_a_stated_share_of_the_hour_is_the_premium_alone(
    ccnl_id: str, level: str, paid: str
) -> None:
    """A multiplier of 0.30 stated for four hours, with the superminimo of 168.

    DMO leaves the superminimo out of the maggiorazione: 4 x 30% x 1680 / 168.
    Unionchimica art. 17 divides the whole 1848 of a quadro by 165, not 175:
    4 x 30% x 11.20.
    """
    ccnl = load_ccnl(ccnl_id)
    chain = MonthlyPayChain(
        base=Decimal(1512),
        seniority=Decimal(168),
        allowances=((_SUPERMINIMO, Decimal(168)),),
    )
    event = OvertimeEvent(
        date(2026, 3, 8), Decimal(4), None, Decimal("0.30"), OvertimeKind.HOLIDAY
    )
    rate = resolve_overtime_rate(event, CCNLOvertimeBands.of(ccnl, 2026, level))

    _, (decision,) = hourly_paid(
        event, rate, HourlyTerms(ccnl=ccnl, chain=chain, level_code=level)
    )

    assert decision.amount == Decimal(paid)
