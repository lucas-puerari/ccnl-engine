"""The signed GPG thirteenth allowance cannot leak to other pay bases."""

from __future__ import annotations

from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.variable_pay.shift_premium.rules import (
    thirteenth_presence_average,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL
    from italian_payroll_engine.period.requests import PeriodCalculationRequest

pytestmark = pytest.mark.census("vigilanza-privata-assiv")


def test_no_work_rules_refuses_a_stated_average() -> None:
    """The absence of any work rules cannot authorize the optional fact."""
    agreement = cast("CCNL", SimpleNamespace(work_rules=None))
    facts = cast(
        "PeriodCalculationRequest",
        SimpleNamespace(thirteenth_presence_average=Decimal(1)),
    )
    with pytest.raises(InvalidInputError, match="no clause puts daily presence"):
        thirteenth_presence_average(agreement, facts, "thirteenth")
