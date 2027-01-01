"""Base lines of the earnings, pension, assistance and kept TFR of a run.

Each line is a stem, a kind, an account, an amount, the pay-item class and
the entry stem when it differs.  The amounts below are small and distinct so
that a swapped account, class or stem shows in the shape of the line.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

from italian_payroll_engine.amount.types import _PeriodAmounts
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.contribution.tfr.services import TfrAccrual
from italian_payroll_engine.fund.assistance.rules import AssistanceContribution
from italian_payroll_engine.ledger.line.base.services import (
    _assistance_lines,
    _earning_lines,
    _kept_tfr,
    _pension_lines,
)
from italian_payroll_engine.ledger.line.services import WITHHOLDING
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.pay_item.facade import (
    BaseSalaryEarning,
    EmployeeWithholdingItem,
    EmployerContributionItem,
    SeniorityEarning,
    TfrAccrualItem,
)
from italian_payroll_engine.pension_fund.rules import PensionContribution

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.allowance.models import Allowance
    from italian_payroll_engine.fund.assistance.rules import AssistanceTerms
    from italian_payroll_engine.ledger.line.services import _BaseLine

_ZERO = Decimal(0)
_EMPLOYER = "employer_contribution_item"


@dataclass(frozen=True)
class _Shape:
    """The fields of a base line that a test compares."""

    stem: str
    kind: str
    account: AccountKind
    amount: Decimal
    item_type: object
    entry_stem: str | None


def _shape(lines: list[_BaseLine]) -> list[_Shape]:
    return [
        _Shape(
            line.stem,
            line.kind,
            line.account,
            line.amount,
            line.item_type,
            line.entry_stem,
        )
        for line in lines
    ]


def _amounts(
    *,
    tfr: TfrAccrual | None = None,
    pension: PensionContribution | None = None,
    assistance: AssistanceContribution | None = None,
) -> _PeriodAmounts:
    return _PeriodAmounts(
        monthly_gross=_ZERO,
        inps_employee=_ZERO,
        inps_employer=_ZERO,
        tfr=tfr if tfr is not None else TfrAccrual(quota=_ZERO),
        period_irpef=_ZERO,
        period_tratt=_ZERO,
        period_surtax=_ZERO,
        period_taxable=_ZERO,
        period_substitute_tax=_ZERO,
        pdr_eligible=_ZERO,
        pension=pension,
        assistance=assistance,
    )


def _allowance(code: str, *, in_kind: bool = False) -> Allowance:
    """Return an allowance of ``code``, paid in cash unless ``in_kind``.

    Returns:
        A stand-in allowance with the two attributes the lines read.
    """
    return cast("Allowance", SimpleNamespace(code=code, in_kind=in_kind))


def test_the_earnings_are_base_seniority_and_each_cash_allowance() -> None:
    """Base 1,000 and seniority 20, plus a cash allowance of 50.

    A benefit in kind of 30 and a zero allowance have no line.
    """
    chain = MonthlyPayChain(
        base=Decimal(1000),
        seniority=Decimal(20),
        allowances=(
            (_allowance("IND"), Decimal(50)),
            (_allowance("VITTO", in_kind=True), Decimal(30)),
            (_allowance("ZERO"), _ZERO),
        ),
    )

    assert _shape(_earning_lines(chain)) == [
        _Shape(
            "base_salary",
            "base_salary_earning",
            AccountKind.CASH_EARNINGS,
            Decimal(1000),
            BaseSalaryEarning,
            "cash_earnings",
        ),
        _Shape(
            "seniority",
            "seniority_earning",
            AccountKind.CASH_EARNINGS,
            Decimal(20),
            SeniorityEarning,
            None,
        ),
        _Shape(
            "allowance_IND",
            "fixed_allowance_earning",
            AccountKind.CASH_EARNINGS,
            Decimal(50),
            None,
            None,
        ),
    ]


def test_a_month_without_seniority_has_no_seniority_line() -> None:
    """Seniority of zero is no line: only the base salary remains."""
    chain = MonthlyPayChain(base=Decimal(1000), seniority=_ZERO, allowances=())

    assert [line.stem for line in _earning_lines(chain)] == ["base_salary"]


def test_the_pension_fund_lines_are_the_worker_the_fund_and_the_solidarity() -> None:
    """Worker 12 withheld, fund 30 and solidarity 2 charged to the employer."""
    pension = PensionContribution(
        terms=None,
        base=Decimal(1000),
        employer=Decimal(30),
        employee=Decimal(12),
        solidarity=Decimal(2),
        deductible=_ZERO,
    )

    assert _shape(_pension_lines(_amounts(pension=pension))) == [
        _Shape(
            "pension_fund_employee",
            WITHHOLDING,
            AccountKind.PENSION_FUND_EMPLOYEE,
            Decimal(12),
            EmployeeWithholdingItem,
            None,
        ),
        _Shape(
            "pension_fund_employer",
            _EMPLOYER,
            AccountKind.PENSION_FUND_EMPLOYER,
            Decimal(30),
            EmployerContributionItem,
            None,
        ),
        _Shape(
            "pension_solidarity",
            _EMPLOYER,
            AccountKind.EMPLOYER_CONTRIBUTIONS,
            Decimal(2),
            EmployerContributionItem,
            None,
        ),
    ]


def test_a_worker_not_in_a_pension_fund_has_no_pension_line() -> None:
    """With no pension contribution the run posts no pension line."""
    assert _pension_lines(_amounts()) == []


def test_the_assistance_lines_are_the_worker_and_the_employer_shares() -> None:
    """Worker share 5 withheld, employer share 7, both to the bilateral fund."""
    assistance = AssistanceContribution(
        terms=cast("AssistanceTerms", None),
        hours=Decimal(160),
        employee=Decimal(5),
        employer=Decimal(7),
    )

    assert _shape(_assistance_lines(_amounts(assistance=assistance))) == [
        _Shape(
            "assistance_employee",
            WITHHOLDING,
            AccountKind.BILATERAL_FUND_EMPLOYEE,
            Decimal(5),
            EmployeeWithholdingItem,
            None,
        ),
        _Shape(
            "assistance_employer",
            _EMPLOYER,
            AccountKind.BILATERAL_FUND_EMPLOYER,
            Decimal(7),
            EmployerContributionItem,
            None,
        ),
    ]


def test_the_tfr_kept_out_of_a_pension_fund_is_one_accrual_line() -> None:
    """A quota of 100 with 60% to the fund keeps 40 in the company."""
    tfr = TfrAccrual(
        quota=Decimal(100), to_pension_fund=True, fund_share=Decimal("0.6")
    )

    assert _shape(_kept_tfr(_amounts(tfr=tfr))) == [
        _Shape(
            "tfr_kept",
            "tfr_accrual_item",
            AccountKind.TFR_ACCRUAL,
            Decimal(40),
            TfrAccrualItem,
            None,
        )
    ]


def test_the_tfr_kept_goes_to_the_treasury_fund_when_it_is_not_in_the_company() -> None:
    """Kept 40 of a quota of 100 at the treasury fund, not in the company."""
    tfr = TfrAccrual(
        quota=Decimal(100),
        to_pension_fund=True,
        fund_share=Decimal("0.6"),
        treasury_fund=True,
    )

    assert [(line.account, line.amount) for line in _kept_tfr(_amounts(tfr=tfr))] == [
        (AccountKind.TFR_TREASURY_FUND, Decimal(40))
    ]


def test_no_tfr_is_kept_when_none_goes_to_a_pension_fund() -> None:
    """Without a pension fund the whole TFR is accrued, none is kept apart."""
    tfr = TfrAccrual(quota=Decimal(100))

    assert _kept_tfr(_amounts(tfr=tfr)) == []
