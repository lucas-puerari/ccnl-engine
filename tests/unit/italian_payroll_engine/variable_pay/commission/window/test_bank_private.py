"""Direct checks of the commission fields read by each clause."""

from __future__ import annotations

from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts
from italian_payroll_engine.variable_pay.commission.window.rules import (
    _read_commission_fields,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest


def _request(level: str, facts: CommissionFacts | None) -> PeriodCalculationRequest:
    """Build the minimal request read by the commission clause.

    Returns:
        The level and stated commission facts with no events or roles.
    """
    return cast(
        "PeriodCalculationRequest",
        SimpleNamespace(level_code=level, commission=facts, events=(), roles=None),
    )


def test_read_fields_without_facts_or_rules() -> None:
    """No facts read nothing; without a clause even stated facts read nothing."""
    ccnl = load_ccnl("commercio-confcommercio")
    assert _read_commission_fields(ccnl, _request("4", None)) == set()
    bare = ccnl.model_copy(update={"work_rules": None})
    assert _read_commission_fields(bare, _request("4", CommissionFacts())) == set()
    assert _read_commission_fields(ccnl, _request("OV1", CommissionFacts())) == {
        "twelve_month_average"
    }
