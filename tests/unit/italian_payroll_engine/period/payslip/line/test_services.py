"""Payslip ledger lines and year-to-date balances."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from italian_payroll_engine.balance.cash.account.models import EarningsYtd, TaxYtd
from italian_payroll_engine.balance.cash.models import TaxCashState
from italian_payroll_engine.balance.competence.models import EmploymentAccrualState
from italian_payroll_engine.balance.models import PeriodState
from italian_payroll_engine.capability.results import CapabilityReport
from italian_payroll_engine.contribution.base.models import InpsBaseYtd
from italian_payroll_engine.contribution.results import ContributionBreakdown
from italian_payroll_engine.extra_month.progress.models import ExtraMonthProgress
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.irpef.results import TaxComputation
from italian_payroll_engine.ledger.models import AccountKind, LedgerEntry
from italian_payroll_engine.pay_item.models import (
    BaseSalaryEarning,
    EmployeeWithholdingItem,
    EmployerContributionItem,
)
from italian_payroll_engine.pay_item.selection.policies import CompetencePeriod
from italian_payroll_engine.pay_item.voce.rules import VoceUnit
from italian_payroll_engine.period.payslip.line.services import (
    _line,
    payslip_lines,
    progressives,
)
from italian_payroll_engine.period.results import PeriodResult
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.provision.models import TfrQuotaYtd
from italian_payroll_engine.variable_pay.benefit.results import BenefitBreakdown


def _entry(account: AccountKind, note: str = "") -> LedgerEntry:
    return LedgerEntry(
        entry_id="entry",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        pay_item_id="item",
        pay_item_kind="base_salary_earning",
        account=account,
        amount=Decimal(100),
        note=note,
    )


def _salary(source: str = "") -> BaseSalaryEarning:
    return BaseSalaryEarning(
        item_id="item",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        quantity=Decimal(2),
        amount=Decimal(100),
        source=source,
    )


def test_earning_goes_only_to_earning_column() -> None:
    """An earning is not also a deduction."""
    line = _line(_entry(AccountKind.CASH_EARNINGS), _salary(), {})
    assert (line.earning, line.deduction) == (Decimal(100), Decimal(0))
    assert line.voce == "base_salary_earning"


def test_deduction_goes_only_to_deduction_column() -> None:
    """A deduction is not also an earning."""
    line = _line(_entry(AccountKind.ORDINARY_TAX), None, {})
    assert (line.earning, line.deduction) == (Decimal(0), Decimal(100))


def test_statutory_line_maps_account_code() -> None:
    """Statutory lines retain their engine account and map its voce."""
    line = _line(_entry(AccountKind.ORDINARY_TAX, "tax"), None, {"ordinary_tax": "TAX"})
    assert (line.voce, line.engine_code, line.description) == (
        "TAX",
        "ordinary_tax",
        "tax",
    )


def test_statutory_line_without_note_uses_account() -> None:
    """An absent note falls back to the account code."""
    assert (
        _line(_entry(AccountKind.ORDINARY_TAX), None, {}).description == "ordinary_tax"
    )


def test_withholding_item_uses_account_not_item_code() -> None:
    """A withholding item is represented by its ledger account."""
    item = EmployeeWithholdingItem(
        item_id="item",
        competence_period=CompetencePeriod(year=2026, month=5),
        payment_date=date(2026, 5, 27),
        quantity=Decimal(1),
        amount=Decimal(100),
    )
    line = _line(_entry(AccountKind.ORDINARY_TAX), item, {})
    assert line.engine_code == "ordinary_tax"
    assert line.voce == "ordinary_tax"


def test_salary_line_maps_item_code_and_preserves_measure() -> None:
    """A pay item supplies its code, unit and amount per unit."""
    line = _line(
        _entry(AccountKind.CASH_EARNINGS),
        _salary("salary"),
        {"base_salary_earning": "SAL"},
    )
    assert (line.voce, line.engine_code) == ("SAL", "base_salary_earning")
    assert (line.quantity, line.unit, line.rate) == (
        Decimal(2),
        VoceUnit.UNITS,
        Decimal(50),
    )


def test_item_description_falls_back_to_note() -> None:
    """Without an item source, the ledger note describes the line."""
    assert (
        _line(
            _entry(AccountKind.CASH_EARNINGS, "ledger note"), _salary(), {}
        ).description
        == "ledger note"
    )


def test_payslip_lines_project_net_pay_entries_in_ledger_order() -> None:
    """The salary keeps its own voce and only the employee's INPS share is shown."""
    salary = _salary()
    employee = EmployeeWithholdingItem(
        item_id="employee-inps",
        competence_period=salary.competence_period,
        payment_date=salary.payment_date,
        quantity=Decimal(1),
        amount=Decimal(10),
    )
    employer = EmployerContributionItem(
        item_id="employer-inps",
        competence_period=salary.competence_period,
        payment_date=salary.payment_date,
        quantity=Decimal(1),
        amount=Decimal(20),
    )
    zero = Decimal(0)
    result = PeriodResult(
        period_id=PeriodId(2026, 5),
        payment_date=salary.payment_date,
        period_gross=Decimal(100),
        period_net=Decimal(90),
        period_employer_cost=Decimal(120),
        closing_state=PeriodState.zero(),
        pay_items=(salary, employee, employer),
        ledger_entries=tuple(
            LedgerEntry(
                entry_id=account.value,
                competence_period=item.competence_period,
                payment_date=item.payment_date,
                pay_item_id=item.item_id,
                pay_item_kind=item.kind,
                account=account,
                amount=item.amount,
            )
            for item, account in (
                (employee, AccountKind.EMPLOYEE_CONTRIBUTIONS),
                (employer, AccountKind.EMPLOYER_CONTRIBUTIONS),
                (salary, AccountKind.CASH_EARNINGS),
            )
        ),
        capability_report=CapabilityReport.empty(2026),
        contribution_breakdown=ContributionBreakdown(Decimal(10), Decimal(20), ()),
        tax_computation=TaxComputation(zero, zero, zero, ()),
        benefit_breakdown=BenefitBreakdown(zero, zero, zero, zero, zero),
    )
    expected = [
        ("employee_contributions", zero, Decimal(10)),
        ("SAL", Decimal(100), zero),
    ]

    lines = payslip_lines(result, {"base_salary_earning": "SAL"})

    assert [(line.voce, line.earning, line.deduction) for line in lines] == expected


def test_progressives_copy_cash_and_select_competence_year() -> None:
    """Cash uses the tax year while INPS and TFR use competence year."""
    state = PeriodState(
        cash=TaxCashState(
            tax_year=2027,
            earnings=EarningsYtd(
                gross=Decimal(100), taxable=Decimal(90), inps_employee=Decimal(10)
            ),
            tax=TaxYtd(irpef=Decimal(20), surtax=Decimal(3)),
        ),
        accrual=EmploymentAccrualState(
            inps_bases=(
                InpsBaseYtd(year=2025, own=Decimal(33)),
                InpsBaseYtd(year=2026, own=Decimal(80)),
            ),
            tfr_quotas=(TfrQuotaYtd(year=2026, amount=Decimal(7)),),
        ),
    )
    ratei = (
        ExtraMonthProgress(
            kind=ExtraMonthKind.THIRTEENTH,
            payment_year=2026,
            months=Decimal(3),
            fraction=Decimal("0.25"),
        ),
    )
    result = progressives(state, 2026, extra_months=ratei)
    assert result.extra_months == ratei
    assert (
        result.tax_year,
        result.gross,
        result.taxable,
        result.inps_employee,
        result.irpef,
        result.surtax,
    ) == (2027, Decimal(100), Decimal(90), Decimal(10), Decimal(20), Decimal(3))
    assert (result.inps_base, result.tfr_accrued) == (Decimal(80), Decimal(7))


def test_progressives_missing_year_defaults_base_and_quota() -> None:
    """No base means zero, while an unknown TFR quota remains absent."""
    state = PeriodState(accrual=EmploymentAccrualState(tfr_quotas_known_from=2027))
    result = progressives(state, 2026)
    assert (result.inps_base, result.tfr_accrued) == (Decimal(0), None)
