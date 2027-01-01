"""Type specifications for contract fields of a period request."""

from datetime import date

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.period.request.contract.types import contract_field_specs
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.run.types import PeriodId


@pytest.mark.parametrize(
    ("field", "allows_none"),
    [("contract_type", False), ("employer", False), ("public_end_of_service", True)],
)
def test_contract_field_names_and_nullability(field: str, allows_none: bool) -> None:
    """The request's contract fields retain their names and optionality."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 27),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
        employer=EmployerProfile(headcount=Headcount(50)),
    )
    specs = [spec for spec in contract_field_specs(request) if spec[0] == field]
    assert len(specs) == 1
    assert specs[0][1] == getattr(request, field)
    assert specs[0][3] is allows_none
