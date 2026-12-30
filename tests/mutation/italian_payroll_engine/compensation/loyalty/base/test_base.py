"""The base of an award on enumerated items and the career it counts.

BCC art. 102: stipendio 4,396.88 and scatti 767.27 always count; of a
preposto indemnity of 220.00, a superminimo of 500.00 and a meal benefit in
kind of 100.00, a clause listing ``indennita_preposto_succursale`` takes the
indemnity only: 4,396.88 + 767.27 + 220.00 = 5,384.15.  A clause without a
list takes the whole cash pay: 4,396.88 + 767.27 + 220.00 + 500.00 =
5,884.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.loyalty.base.rules import (
    award_pay,
    counted_months,
)
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.seniority.inputs import SeniorityFact, SenioritySource
from tests.unit.italian_payroll_engine.builders import _series

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.loyalty.models import LoyaltyPremium


def _allowance(code: str, amount: str, *, in_kind: bool = False) -> Allowance:
    return Allowance(
        code=code,
        description=code,
        monthly=TimeSeries.model_validate(_series(amount)),
        in_kind=in_kind,
        provenance=None,
    )


_CHAIN = MonthlyPayChain(
    base=Decimal("4396.88"),
    seniority=Decimal("767.27"),
    allowances=(
        (_allowance("indennita_preposto_succursale", "220.00"), Decimal("220.00")),
        (_allowance("superminimo", "500.00"), Decimal("500.00")),
        (_allowance("mensa", "100.00", in_kind=True), Decimal("100.00")),
    ),
)


def _clause(
    codes: tuple[str, ...] | None = None, basis: str = "career"
) -> LoyaltyPremium:
    return cast(
        "LoyaltyPremium",
        SimpleNamespace(base_allowances=codes, service_basis=basis),
    )


def test_listed_codes_restrict_the_allowances() -> None:
    """5,384.15 with the indemnity listed; 5,164.15 with an empty list."""
    listed = _clause(("indennita_preposto_succursale", "assegno_ex_differenza_tabelle"))
    assert award_pay(_CHAIN, listed) == Decimal("5384.15")
    assert award_pay(_CHAIN, _clause(())) == Decimal("5164.15")


def test_without_a_list_the_whole_cash_pay_counts() -> None:
    """5,884.15: every cash allowance, the benefit in kind left out."""
    assert award_pay(_CHAIN, _clause(None)) == Decimal("5884.15")


def test_a_career_clause_reads_the_career_months() -> None:
    """72 service and 299 career months on 15 March 2026: 300 on 15 April.

    A recognised-service clause reads the 73 service months instead; a
    career clause without the career stated reads them too.
    """
    fact = SeniorityFact(
        months=72,
        as_of=date(2026, 3, 15),
        source=SenioritySource.EMPLOYER_RECORDS,
        career_months=299,
    )
    day = date(2026, 4, 15)
    assert counted_months(fact, _clause(), day) == 300
    assert counted_months(fact, _clause(basis="recognised"), day) == 73
    unstated = SeniorityFact(
        months=72, as_of=date(2026, 3, 15), source=SenioritySource.EMPLOYER_RECORDS
    )
    assert counted_months(unstated, _clause(), day) == 73
