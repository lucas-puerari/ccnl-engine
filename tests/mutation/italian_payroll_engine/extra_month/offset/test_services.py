"""Art. 143: only pre-existing remuneration months offset the fourteenth."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.employment.period.inputs import EmploymentPeriod
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.extra_month.offset.services import (
    offset_fourteenth,
    prior_extra_issue,
)
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import (
    bundled_policies,
    bundled_repository,
    calculate_period,
)
from italian_payroll_engine.run.models import PayrollRun
from italian_payroll_engine.run.types import PeriodId

if TYPE_CHECKING:
    from italian_payroll_engine.period.results import PeriodResult


def _june(
    amount: Decimal | None,
    *,
    hired: date | None = date(2020, 1, 1),
) -> PeriodResult:
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=6),
        payment_date=date(2026, 6, 28),
        ccnl_id="studi-professionali-confprofessioni",
        level_code="4",
        employer=EmployerProfile(provincial_pay_element=False, headcount=Headcount(10)),
        run=PayrollRun.fourteenth(2026, 6),
        employment_period=None if hired is None else EmploymentPeriod(hired),
        prior_extra_month_amount=amount,
    )
    return calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )


def test_june_fourteenth_offset_and_no_prior_amount() -> None:
    """Level 4 June: 1,595.42 minus 400 = 1,195.42; zero = 1,595.42."""
    assert _june(Decimal(0)).period_gross == Decimal("1595.42")
    reduced = _june(Decimal(400))
    assert reduced.period_gross == Decimal("1195.42")
    assert not any(i.code == "prior_extra_month_unknown" for i in reduced.issues)
    assert _june(Decimal(2000)).period_gross == Decimal(0)


def test_historical_amount_unknown_blocks_only_if_clause_can_bite() -> None:
    """Missing historical fact blocks old hires, not 2025 hires: full 1,595.42."""
    old = _june(None)
    assert old.period_gross == Decimal("1595.42")
    assert any(i.fact == "prior_extra_month_amount" for i in old.issues)
    recent = _june(None, hired=date(2025, 1, 1))
    assert recent.period_gross == Decimal("1595.42")
    assert not any(i.fact == "prior_extra_month_amount" for i in recent.issues)
    assert _june(Decimal(400), hired=date(2025, 1, 1)).period_gross == Decimal(
        "1595.42"
    )


def test_termination_settles_only_the_fourteenth_difference() -> None:
    """March termination: 9/12 x 1,595.42 = 1,196.57, less 300 = 896.57."""
    request = PeriodCalculationRequest(
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="studi-professionali-confprofessioni",
        level_code="4",
        employer=EmployerProfile(provincial_pay_element=False, headcount=Headcount(10)),
        run=PayrollRun.regular(2026, 3),
        employment_period=EmploymentPeriod(date(2020, 1, 1), date(2026, 3, 31)),
        prior_extra_month_amount=Decimal(400),
    )
    result = calculate_period(
        request, repo=bundled_repository(), resolver=bundled_policies()
    )
    extra = {
        item.month_number: item.amount
        for item in result.pay_items
        if item.kind == "extra_month_earning"
    }
    assert extra == {13: Decimal("398.86"), 14: Decimal("896.57")}


def test_partial_rateo_offsets_only_its_accrued_share() -> None:
    """Three twelfths of 1,595.42 = 398.86; less 3/12 of 400 = 298.86."""
    rule = (
        bundled_repository()
        .load_ccnl("studi-professionali-confprofessioni")
        .parameters.fourteenth_prior_extra_offset
    )
    chain = MonthlyPayChain(base=Decimal("398.86"), seniority=Decimal(0), allowances=())
    result = offset_fourteenth(
        chain,
        rule,
        EmploymentPeriod(date(2020, 1, 1)),
        Decimal(400),
        Decimal("0.25"),
    )
    assert result.base == Decimal("298.86")


@pytest.mark.parametrize(
    ("credit", "seniority", "first"), [(130, 20, 40), (170, 0, 20)]
)
def test_offset_can_reach_seniority_and_allowances(
    credit: int, seniority: int, first: int
) -> None:
    """Against 100 base and 50 seniority, 130 leaves 20 seniority.

    A credit of 170 also cuts the first allowance by 20, not the second.
    """
    contract = bundled_repository().load_ccnl("studi-professionali-confprofessioni")
    allowance = contract.level_by_code("1").fixed_allowances[0]
    chain = MonthlyPayChain(
        base=Decimal(100),
        seniority=Decimal(50),
        allowances=(
            (allowance, Decimal(40)),
            (allowance.model_copy(update={"code": "second"}), Decimal(30)),
        ),
    )
    result = offset_fourteenth(
        chain,
        contract.parameters.fourteenth_prior_extra_offset,
        EmploymentPeriod(date(2020, 1, 1)),
        Decimal(credit),
        Decimal(1),
    )
    assert (result.base, result.seniority) == (Decimal(0), Decimal(seniority))
    assert [amount for _, amount in result.allowances] == [Decimal(first), Decimal(30)]


def test_negative_historical_amount_is_rejected() -> None:
    """Negative credit is invalid rather than raising the July amount."""
    with pytest.raises(InvalidInputError):
        _june(Decimal(-1))


@pytest.mark.parametrize(
    ("ccnl_id", "status", "blocks"),
    [
        ("studi-professionali-confprofessioni", CalculationStatus.INCOMPLETE, True),
        ("commercio-confcommercio", CalculationStatus.PROVISIONAL, False),
    ],
    ids=["studi", "commercio"],
)
def test_a_rare_clause_gives_a_notice(
    ccnl_id: str, status: CalculationStatus, *, blocks: bool
) -> None:
    """An unknown amount stops the run, but for a ``notice_only`` rule."""
    rule = load_ccnl(ccnl_id).parameters.fourteenth_prior_extra_offset
    issue = prior_extra_issue(rule, None, None)

    assert issue is not None
    assert (issue.status, issue.blocks) == (status, blocks)
    assert issue.fact == "prior_extra_month_amount"
    assert prior_extra_issue(rule, None, Decimal(0)) is None
