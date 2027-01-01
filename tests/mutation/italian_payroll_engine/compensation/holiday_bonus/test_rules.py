"""A bonus measured in minutes: the monthly pay its hour is taken from."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.allowance.models import Allowance
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.holiday_bonus.rules import full_year, measure

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_CCNL = load_ccnl("metalmeccanico-federmeccanica")
_CLAUSE = _CCNL.parameters.holiday_bonus


def _allowance(code: str, *, individual: bool = False) -> Allowance:
    return Allowance.model_validate({
        "code": code,
        "description": code,
        "individual": individual,
        "monthly": {
            "periods": [{"valid_from": "2020-01-01", "valid_until": None, "value": "1"}]
        },
    })


def _context() -> RunContext:
    """Return March 2026 of a worker with 2000 euro of monthly pay.

    Returns:
        A context of 1700 of minimo, 60 of seniority, a cash allowance of 40 and
        an individual element of 200.
    """
    chain = MonthlyPayChain(
        base=Decimal(1700),
        seniority=Decimal(60),
        allowances=(
            (_allowance("CASH"), Decimal(40)),
            (_allowance("OWN", individual=True), Decimal(200)),
        ),
    )
    return cast(
        "RunContext",
        SimpleNamespace(
            regular_chain=chain,
            contract=SimpleNamespace(
                ccnl=_CCNL, tctx=SimpleNamespace(competence=date(2026, 3, 1))
            ),
        ),
    )


def test_the_minutes_of_the_hour_of_the_whole_pay() -> None:
    """670 minutes of 2000 / 173 euro an hour are 129.09 euro."""
    assert _CLAUSE is not None

    value = full_year(_context(), _CLAUSE)

    assert value.quantize(Decimal("0.01")) == Decimal("129.09")


def test_what_a_bonus_in_minutes_is_computed_from() -> None:
    """The whole monthly pay and the 670 minutes of the clause."""
    assert _CLAUSE is not None

    assert measure(_context(), _CLAUSE) == {"monthly": Decimal(2000), "minutes": "670"}
