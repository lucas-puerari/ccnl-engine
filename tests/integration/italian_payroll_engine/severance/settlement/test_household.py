"""A household settles the TFR without a tax and asks for no fact of one."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import DataIntegrityError
from italian_payroll_engine.events import TerminationTFREvent
from italian_payroll_engine.inputs import (
    ContributableHours,
    TfrFundBalance,
    WeeklyHours,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.integration.italian_payroll_engine.severance.settlement.test_services_wiring import (  # noqa: E501
    _codes,
    _ledger,
    _run,
    _settlement,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult

_END = date(2026, 1, 31)
_HIRED = date(2024, 1, 1)


def _household(**kwargs: Any) -> PeriodResult:  # noqa: ANN401
    kwargs.setdefault("tfr_fund", TfrFundBalance(2025, Decimal(1000)))
    return _run(
        ccnl_id="lavoro-domestico-convivente",
        level_code="BS",
        weekly_hours=WeeklyHours(Decimal(54)),
        contributable_hours=ContributableHours(Decimal(234)),
        employment_period=EmploymentPeriod(_HIRED, _END),
        tfr_treasury_fund=None,
        **kwargs,
    )


def test_the_tax_is_nil_and_needs_nothing() -> None:
    """1000 with 3.63 of revaluation, whole; the inputs are those of the TFR."""
    result = _household()
    due, tax = _settlement(result)

    assert due.status is tax.status is CalculationStatus.FINAL
    assert due.inputs["revaluation"] == Decimal("3.63")
    assert (tax.reason_code, tax.amount) == ("not_withholding_agent", Decimal(0))
    assert tax.capability == "termination_tfr"
    assert tax.rule_version == "2026"
    assert tax.inputs == due.inputs
    assert "taxable" not in tax.inputs
    assert _ledger(result, AccountKind.SEPARATE_TAX) == Decimal(0)
    assert _ledger(result, AccountKind.TFR_SETTLEMENT) == due.amount
    assert not [c for c in _codes(result) if "tfr" in c]


def test_an_unknown_fund_is_still_asked_for() -> None:
    """The payout needs the fund: both decisions stay incomplete."""
    result = _household(tfr_fund=None)

    assert {d.status for d in _settlement(result)} == {CalculationStatus.INCOMPLETE}
    assert "tfr_settlement_required_fact_missing" in _codes(result)


def test_a_rate_stated_for_a_household_is_refused() -> None:
    """A separate tax cannot be posted by an employer that withholds none."""
    with pytest.raises(DataIntegrityError, match="not a withholding agent"):
        _household(
            tfr_fund=TfrFundBalance(2025, Decimal(1000), Decimal(0), Decimal(0)),
            events=(TerminationTFREvent(_END, separate_tax_rate=Decimal("0.23")),),
        )
