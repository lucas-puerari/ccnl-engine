"""The agreed diaria: the days not travelled and the share that is pay."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from tests.integration.italian_payroll_engine.variable_pay.travel.test_handlers import (
    _run,
)
from tests.unit.italian_payroll_engine.variable_pay.travel.test_daily_share import _trip

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult
    from italian_payroll_engine.variable_pay.travel.inputs import TravelAllowanceEvent

pytestmark = pytest.mark.census("commercio-confcommercio")
_OV1 = ("commercio-confcommercio", "OV1")


def _idle(**changes: object) -> TravelAllowanceEvent:
    return _trip(**{
        "outside_municipality": False,
        "overnight": None,
        "daily_amount": Decimal(60),
        "tfr_base": None,
        "not_travelled": True,
        **changes,
    })


def _travel(result: PeriodResult) -> dict[str, object]:
    (decision,) = (d for d in result.decisions if d.reason_code == "not_travelled")
    return {**decision.inputs, "taxable": decision.amount}


def test_the_days_not_travelled_are_taxed_in_full() -> None:
    """40 days at 12.34 x 2/5 = 4.936: 197.44, rounded on the total."""
    inputs = _travel(_run(_idle(days=40, daily_amount=Decimal("12.34")), ccnl=_OV1))

    assert inputs["taxable"] == Decimal("197.44")
    assert inputs["exempt_amount"] == Decimal(0)
    assert inputs["tfr_base"] == "above_exempt"
