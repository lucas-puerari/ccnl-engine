"""The two yearly quotas of Federmeccanica, text of 22 November 2025.

MetApprendo, Sez. IV Tit. V art. 7 (p. 167): 1.50 a year from the employer by
April, for the staff in force on 31 December before.  Allegato 2 (pp.
197-198): 30.00 withheld in June 2026, 2027 and 2028 from who is not a member
of a union and has not refused.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine import (
    EmployerProfile,
    Employment,
    Headcount,
    PayrollEngine,
    PayrollRun,
    PeriodInput,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.fund.health.default.policies import ON_STATEMENT
from italian_payroll_engine.fund.health.models import ContractualFund
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    WorkerCategory,
)

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("metalmeccanico-federmeccanica")

_CCNL = "metalmeccanico-federmeccanica"
_OLD = date(2025, 12, 31)


def _run(
    month: int, funds: frozenset[str] | None = None, hired: date = _OLD
) -> PeriodResult:
    return PayrollEngine.bundled().calculate_period(
        PeriodInput(
            run=PayrollRun.regular(2026, month),
            payment_date=date(2026, month, 27),
            employment=Employment(
                ccnl_id=_CCNL,
                level_code="C3",
                category=WorkerCategory.OPERAIO,
                contract_type=Permanent(),
                employment_period=EmploymentPeriod(hired),
                seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
                pension_fund=NoPensionFund(),
                tfr_treasury_fund=False,
            ),
            employer=EmployerProfile(headcount=Headcount(20), contractual_funds=funds),
        )
    )


def _paid(result: PeriodResult, code: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.item_id.startswith(code)]


def _fund(code: str) -> ContractualFund:
    funds = load_ccnl(_CCNL).parameters.health_funds
    return next(f for f in funds if f.code == code)


@pytest.mark.parametrize(
    ("month", "hired", "paid"),
    [
        pytest.param(4, _OLD, ["1.50"], id="april"),
        pytest.param(3, _OLD, [], id="march"),
        pytest.param(5, _OLD, [], id="may"),
        pytest.param(4, date(2026, 1, 1), [], id="hired-in-the-year"),
    ],
)
def test_the_quota_of_metapprendo(month: int, hired: date, paid: list[str]) -> None:
    """1.50 in April, for who was in force on 31 December."""
    result = _run(month, hired=hired)
    assert _paid(result, "metapprendo") == [Decimal(p) for p in paid]


def test_the_union_quota_is_off_the_net_pay() -> None:
    """30.00 less in the pocket, the same gross and the same tax."""
    plain, named = _run(6, frozenset()), _run(6, frozenset({"union_quota"}))
    assert _paid(plain, "union_quota") == []
    assert _paid(named, "union_quota") == [Decimal("30.00")]
    assert plain.period_net - named.period_net == Decimal("30.00")
    assert named.period_gross == plain.period_gross


def test_the_union_quota_is_not_withheld_in_july() -> None:
    """Named or not, only June has it."""
    assert _paid(_run(7, frozenset({"union_quota"})), "union_quota") == []


@pytest.mark.parametrize(
    ("month", "funds", "notices"),
    [
        pytest.param(6, None, 1, id="june"),
        pytest.param(6, frozenset[str](), 0, id="june-stated"),
        pytest.param(5, None, 0, id="may"),
        pytest.param(7, None, 0, id="july"),
    ],
)
def test_the_notice_of_june(
    month: int, funds: frozenset[str] | None, notices: int
) -> None:
    """Said only in the month of the quota, when the employer states nothing."""
    found = [i for i in _run(month, funds).issues if i.code == ON_STATEMENT]
    assert len(found) == notices
    assert all("union_quota" in i.message and not i.blocks for i in found)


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
