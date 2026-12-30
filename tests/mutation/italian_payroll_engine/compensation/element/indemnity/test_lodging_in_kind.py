"""The service lodging a notice indemnity counts (art. 2121 c. 3 c.c.)."""

from __future__ import annotations

from decimal import Decimal

from italian_payroll_engine.compensation.element.indemnity.rules import lodging_in_kind
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance


def _allowance(code: str, *, in_kind: bool, lodging: str | None) -> Allowance:
    period = {"valid_from": "2020-01-01", "valid_until": None, "value": "1.00"}
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "monthly": {"periods": [period]},
        "in_kind": in_kind,
        "lodging": lodging,
    })


def test_only_the_lodging_given_in_kind_counts() -> None:
    """19.34 and 1.72: not the cash of the heating nor the board."""
    allowances = (
        (_allowance("housing", in_kind=True, lodging="housing"), Decimal("19.34")),
        (_allowance("energy", in_kind=True, lodging="energy"), Decimal("1.72")),
        (
            _allowance("cash", in_kind=False, lodging="heating_substitute"),
            Decimal("33.96"),
        ),
        (_allowance("board", in_kind=True, lodging=None), Decimal("50.00")),
        (_allowance("plain", in_kind=False, lodging=None), Decimal("70.00")),
    )
    chain = MonthlyPayChain(
        base=Decimal(1000), seniority=Decimal(0), allowances=allowances
    )

    assert lodging_in_kind(chain) == Decimal("21.06")


def test_a_pay_without_a_lodging() -> None:
    """Nothing is added to the pay of who has no lodging."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=Decimal(0), allowances=())

    assert lodging_in_kind(chain) == 0
