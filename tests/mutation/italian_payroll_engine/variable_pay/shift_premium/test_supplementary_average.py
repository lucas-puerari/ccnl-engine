"""Caller-stated deferred supplementary-work average, with no stored balances."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    extra_month_supplementary_average,
    monthly_supplementary_average,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

_ASSIV = load_ccnl("vigilanza-privata-assiv")
_OTHER = load_ccnl("metalmeccanico-federmeccanica")


def _request(value: Decimal | None) -> PeriodCalculationRequest:
    return cast(
        "PeriodCalculationRequest", SimpleNamespace(supplementary_average=value)
    )


@pytest.mark.parametrize("value", [None, Decimal(0), Decimal("84.91")])
def test_monthly_stated_average(value: Decimal | None) -> None:
    """None adds nothing; zero and positive amounts are both valid statements."""
    assert monthly_supplementary_average(_ASSIV, _request(value)) == (value or 0)


@pytest.mark.parametrize("kind", ["thirteenth", "fourteenth", "regular", "termination"])
def test_only_extra_months_hold_the_whole_average(kind: str) -> None:
    """The paying run, not the month of work, carries the average."""
    assert extra_month_supplementary_average(
        _ASSIV, _request(Decimal("84.91")), kind
    ) == (Decimal("84.91") if kind in {"thirteenth", "fourteenth"} else 0)


@pytest.mark.parametrize(
    "agreement", [_OTHER, _ASSIV.model_copy(update={"work_rules": None})]
)
def test_stated_average_requires_clause(agreement: CCNL) -> None:
    """No work rules and no clause both reject an explicit zero."""
    with pytest.raises(InvalidInputError) as error:
        monthly_supplementary_average(agreement, _request(Decimal(0)))
    assert error.value.field == "PeriodFacts.supplementary_average"
    assert error.value.feature == "extra_month"
    assert monthly_supplementary_average(agreement, _request(None)) == 0
