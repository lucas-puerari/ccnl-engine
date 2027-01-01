"""A flat-pay agreement keeps its minimum even at reduced hours."""

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.services import _part_time
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.errors import InvalidInputError

_CCNL = "lavoro-domestico-convivente-orario-ridotto"
_CHAIN = MonthlyPayChain(Decimal(720), Decimal(30), ())


@pytest.mark.parametrize("hours", [None, Decimal(29), Decimal(30)])
def test_live_in_reduced_hours_pay_keeps_the_whole_minimum(
    hours: Decimal | None,
) -> None:
    """Domestic work art. 14: the reduced live-in regime is flat through 30h."""
    found = _part_time(load_ccnl(_CCNL), _CHAIN, hours, Decimal(30))

    assert found is _CHAIN
    assert (found.base, found.seniority) == (Decimal(720), Decimal(30))


@pytest.mark.parametrize("hours", [Decimal(31)])
def test_live_in_reduced_hours_above_the_ceiling_are_refused(hours: Decimal) -> None:
    """The reduced regime cannot be used for a stated 31-hour week."""
    with pytest.raises(InvalidInputError) as error:
        _part_time(load_ccnl(_CCNL), _CHAIN, hours, Decimal(30))

    assert (error.value.field, error.value.feature) == (
        "Employment.weekly_hours",
        "employment_facts",
    )
    assert (
        str(error.value) == f"CCNL {_CCNL} pays its minimum up to 30 weekly hours; "
        "the employment states 31"
    )
