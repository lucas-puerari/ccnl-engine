"""Occupational fund branches: birthday, base, surcharge, and optional fund."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.contribution.occupational_fund.models import (
    OccupationalFund,
)
from italian_payroll_engine.contribution.occupational_fund.services import (
    pension_fraction,
    with_occupational_fund,
)
from italian_payroll_engine.contribution.results import ContributionBreakdown

if TYPE_CHECKING:
    from italian_payroll_engine.amount.types import _AmountsInput


@pytest.mark.parametrize(
    ("birth", "expected"),
    [
        (None, Decimal(1)),
        (date(1970, 1, 1), Decimal(1)),
        (date(1961, 3, 1), Decimal(0)),
        (date(1961, 3, 16), Decimal(15) / Decimal(31)),
        (date(1960, 1, 1), Decimal(0)),
    ],
)
def test_pension_span(birth: date | None, expected: Decimal) -> None:
    """The birthday itself carries no pension contribution."""
    assert pension_fraction(date(2026, 3, 1), date(2026, 3, 31), birth, 65) == expected


def test_leap_birthday_and_partial_span() -> None:
    """A 29 February birthday stops at 28 February in a nonleap year."""
    assert pension_fraction(
        date(2025, 2, 20), date(2025, 2, 28), date(1960, 2, 29), 65
    ) == Decimal(8) / Decimal(9)
    assert (
        pension_fraction(date(2026, 3, 16), date(2026, 3, 20), date(1961, 3, 16), 65)
        == 0
    )


def test_shares_on_actual_pay_and_without_fund() -> None:
    """Never lift the ENPAIA base to the INPS daily minimum."""
    rates = OccupationalFund(
        pension_employer=Decimal(".025"),
        pension_employee=Decimal(".015"),
        injury_employer=Decimal(".005"),
        injury_employee=Decimal(".005"),
        tfr_employer=Decimal(".06"),
        surcharge=Decimal(".04"),
        pension_until_age=65,
    )
    original = ContributionBreakdown(
        employee=Decimal(0), employer=Decimal(0), components=()
    )
    assert with_occupational_fund(
        cast("_AmountsInput", SimpleNamespace(occupational_fund=None)), original
    ) == (original, Decimal(0))
    ns = SimpleNamespace(
        occupational_fund=rates,
        monthly_gross=Decimal("1217.23"),
        event_inps_base=Decimal(0),
        occupational_pension_fraction=Decimal(1),
        inps_minimum=Decimal("1763.84"),
    )
    inp = cast("_AmountsInput", ns)
    result, rate = with_occupational_fund(inp, original)
    assert (result.employee, result.employer, rate) == (
        Decimal("24.35"),
        Decimal("114.91"),
        Decimal(".020"),
    )
    assert all(c.base != inp.inps_minimum for c in result.components)
    ns.occupational_pension_fraction = Decimal(0)
    old, rate = with_occupational_fund(inp, original)
    assert (old.employee, rate) == (Decimal("6.09"), Decimal(".005"))
    assert old.employer == Decimal("82.53")
    ns.monthly_gross = Decimal(0)
    empty, _ = with_occupational_fund(inp, original)
    assert empty.employee == empty.employer == 0
    ns.monthly_gross = Decimal("1217.23")
    ns.occupational_fund = rates.model_copy(update={"tfr_employer": Decimal(0)})
    no_tfr, _ = with_occupational_fund(inp, original)
    assert no_tfr.employer == Decimal("6.58")
