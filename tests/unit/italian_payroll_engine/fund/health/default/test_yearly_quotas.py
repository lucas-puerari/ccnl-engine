"""The two yearly quotas of Federmeccanica, text of 22 November 2025.

MetApprendo, Sez. IV Tit. V art. 7 (p. 167): 1.50 a year from the employer by
April, for the staff in force on 31 December before.  Allegato 2 (pp.
197-198): 30.00 withheld in June 2026, 2027 and 2028 from who is not a member
of a union and has not refused.
"""

from __future__ import annotations

from datetime import date

import pytest
from pydantic import ValidationError

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.models import ContractualFund

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_CCNL = "metalmeccanico-federmeccanica"


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl(_CCNL).parameters.health_funds
    return next(f for f in funds if f.code == code)


@pytest.mark.parametrize(
    ("year", "charged"), [(2026, True), (2028, True), (2029, False)]
)
def test_the_three_years_of_the_union_quota(year: int, *, charged: bool) -> None:
    """2026, 2027 and 2028 only."""
    assert _fund("union_quota").charged_on(date(year, 6, 1)) is charged


def test_the_staff_of_the_year_before_needs_a_yearly_fund() -> None:
    """A fund charged every month cannot leave out who was hired in the year."""
    data = _fund("metapprendo").model_dump(exclude={"charged_in_month"})
    with pytest.raises(ValidationError, match="prior_year_staff"):
        ContractualFund.model_validate(data)
