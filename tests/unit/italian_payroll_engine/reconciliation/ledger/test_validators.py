"""What each ledger invariant reports when a run breaks it."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.balance.cash.account.models import TaxYtd
from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.irpef.prior.rules import PriorTotals, prior_decision
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.ledger import validators
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
    YEAR,
    ResultBuilder,
    ledger_entry,
)


def test_a_gross_that_is_not_the_cash_earnings_reports_both_totals() -> None:
    """3,000 of gross against 2,999 posted to the cash earnings."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(2999))
    result = ResultBuilder(ledger_entries=(cash,)).build()

    assert validators.check_gross_identity(result) == [
        ReconciliationViolation(
            InvariantCode.GROSS_IDENTITY,
            "period_gross != CASH_EARNINGS ledger total",
            Decimal(3000),
            Decimal(2999),
        )
    ]


@pytest.mark.parametrize(
    ("withholding_item_id", "violations"),
    [
        ("salary", [InvariantCode.EARNING_CONTRIBUTION_EXCLUSIVE]),
        ("contribution", []),
    ],
)
def test_only_an_item_in_both_cash_earnings_and_employee_contributions_is_flagged(
    withholding_item_id: str, violations: list[InvariantCode]
) -> None:
    """The two accounts can coexist, but cannot share a pay item."""
    cash = ledger_entry("salary", AccountKind.CASH_EARNINGS, Decimal(100))
    contribution = ledger_entry(
        "inps", AccountKind.EMPLOYEE_CONTRIBUTIONS, Decimal(10)
    ).model_copy(update={"pay_item_id": withholding_item_id})
    result = ResultBuilder(ledger_entries=(cash, contribution)).build()

    assert [
        violation.invariant_id
        for violation in validators.check_earning_contribution_exclusive(result)
    ] == violations


def test_a_net_the_ledger_does_not_reach_reports_both_totals() -> None:
    """2,999 earned and nothing withheld, against 2,000 of net."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(2999))
    result = ResultBuilder(ledger_entries=(cash,)).build()

    assert validators.check_net_identity(result) == [
        ReconciliationViolation(
            InvariantCode.NET_IDENTITY,
            "Net identity violated: ledger-derived net != period_net",
            Decimal(2000),
            Decimal(2999),
        )
    ]


@pytest.mark.parametrize(
    ("account", "net"),
    [
        (AccountKind.CREDITS, 110),
        (AccountKind.TAX_REFUNDS, 110),
        (AccountKind.SURTAX_REFUNDS, 110),
        (AccountKind.TFR_SETTLEMENT, 110),
        (AccountKind.CREDIT_RECOVERIES, 90),
        (AccountKind.EMPLOYEE_CONTRIBUTIONS, 90),
        (AccountKind.BILATERAL_FUND_EMPLOYEE, 90),
        (AccountKind.PENSION_FUND_EMPLOYEE, 90),
        (AccountKind.EMPLOYEE_DEDUCTIONS, 90),
        (AccountKind.SUBSTITUTE_TAX, 90),
        (AccountKind.ORDINARY_TAX, 90),
        (AccountKind.SURTAX, 90),
        (AccountKind.SEPARATE_TAX, 90),
        (AccountKind.PERSONAL_WITHHOLDINGS, 90),
        (AccountKind.NET_PAY_DEBT_RECOVERY, 90),
    ],
)
def test_net_identity_applies_the_direction_of_each_cash_movement(
    account: AccountKind, net: int
) -> None:
    """On 100 of earnings, 10 paid gives 110; 10 withheld leaves 90."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(100))
    movement = ledger_entry("movement", account, Decimal(10))
    result = ResultBuilder(
        period_net=Decimal(net), ledger_entries=(cash, movement)
    ).build()

    assert validators.check_net_identity(result) == []


@pytest.mark.parametrize(
    ("withheld_account", "shortfall_account"),
    [
        (AccountKind.CREDIT_RECOVERIES, AccountKind.CREDIT_RECOVERY_SHORTFALL),
        (AccountKind.EMPLOYEE_CONTRIBUTIONS, AccountKind.NET_PAY_SHORTFALL),
    ],
)
def test_net_identity_adds_back_the_shortfall(
    withheld_account: AccountKind, shortfall_account: AccountKind
) -> None:
    """100 earned minus 110 withheld plus 10 carried gives zero net pay."""
    lines = (
        ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(100)),
        ledger_entry("withheld", withheld_account, Decimal(110)),
        ledger_entry("shortfall", shortfall_account, Decimal(10)),
    )
    result = ResultBuilder(period_net=Decimal(0), ledger_entries=lines).build()

    assert validators.check_net_identity(result) == []


def test_an_employer_cost_the_ledger_does_not_reach_reports_both_totals() -> None:
    """2,999 of pay and no employer charge, against 3,400 of cost."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(2999))
    result = ResultBuilder(ledger_entries=(cash,)).build()

    assert validators.check_employer_cost_identity(result) == [
        ReconciliationViolation(
            InvariantCode.EMPLOYER_COST_IDENTITY,
            "Employer cost identity violated",
            Decimal(3400),
            Decimal(2999),
        )
    ]


@pytest.mark.parametrize(
    "account",
    [
        AccountKind.BILATERAL_FUND_EMPLOYER,
        AccountKind.TFR_TREASURY_FUND,
        AccountKind.PENSION_FUND_TFR,
    ],
)
def test_employer_cost_includes_the_bilateral_share_and_tfr_paid_to_funds(
    account: AccountKind,
) -> None:
    """100 of cash pay and 10 posted to a fund cost the employer 110."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(100))
    fund = ledger_entry("fund", account, Decimal(10))
    result = ResultBuilder(
        period_employer_cost=Decimal(110), ledger_entries=(cash, fund)
    ).build()

    assert validators.check_employer_cost_identity(result) == []


@pytest.mark.parametrize(("cost", "kept"), [(70, True), (100, False)])
def test_an_advance_an_institution_gives_back_is_no_cost(
    cost: int, *, kept: bool
) -> None:
    """Of 100 of cash pay INPS gives back 30: the cost is 70, not 100."""
    cash = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(100))
    built = ResultBuilder(period_employer_cost=Decimal(cost), ledger_entries=(cash,))
    result = replace(built.build(), recovered_advances=Decimal(30))

    violations = validators.check_employer_cost_identity(result)
    assert [v.actual for v in violations] == ([] if kept else [Decimal(70)])


@pytest.mark.parametrize("occupational", [False, True])
def test_occupational_tfr_excludes_the_ordinary_quota_but_not_pension_cost(
    *, occupational: bool
) -> None:
    """The ENPAIA occupational charge replaces the quota, not the pension share."""
    lines = (
        ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(1000)),
        ledger_entry("employer", AccountKind.EMPLOYER_CONTRIBUTIONS, Decimal(200)),
        ledger_entry("quota", AccountKind.TFR_ACCRUAL, Decimal(70)),
        ledger_entry("pension", AccountKind.PENSION_FUND_EMPLOYER, Decimal(15)),
    )
    cost = Decimal(1000 + 200 + 15 + (0 if occupational else 70))
    component = ContributionComponent(
        "occupational_tfr_employer",
        Decimal(1000),
        Decimal("0.06") if occupational else Decimal(0),
        Decimal(60) if occupational else Decimal(0),
    )
    result = replace(
        ResultBuilder(period_employer_cost=cost, ledger_entries=lines).build(),
        contribution_breakdown=ContributionBreakdown(
            Decimal(0), Decimal(200), (component,)
        ),
    )
    assert validators.check_employer_cost_identity(result) == []


def test_irpef_to_date_must_advance_by_the_tax_posted() -> None:
    """400 posted while the year to date moves by 500."""
    tax = ledger_entry("irpef", AccountKind.ORDINARY_TAX, Decimal(400))
    result = ResultBuilder(ledger_entries=(tax,)).build()

    assert validators.check_irpef_withheld_continuity(result, OPENING) == [
        ReconciliationViolation(
            InvariantCode.IRPEF_WITHHELD_CONTINUITY,
            "IRPEF delta != net ORDINARY_TAX",
            Decimal(400),
            Decimal(500),
        )
    ]


@pytest.mark.parametrize(
    ("account", "code", "closing_irpef"),
    [
        pytest.param(AccountKind.ORDINARY_TAX, "1001", 120, id="current-year"),
        pytest.param(AccountKind.ORDINARY_TAX, "1066", 100, id="prior-year"),
        pytest.param(AccountKind.ORDINARY_TAX, "4730", 100, id="730-advance"),
        pytest.param(AccountKind.ORDINARY_TAX, "4731", 100, id="730-balance"),
        pytest.param(AccountKind.ORDINARY_TAX, "1630", 100, id="730-interest"),
        pytest.param(AccountKind.TAX_REFUNDS, None, 80, id="refund"),
    ],
)
def test_irpef_ytd_changes_for_current_year_tax_and_refunds_only(
    account: AccountKind, code: str | None, closing_irpef: int
) -> None:
    """From 100 YTD, 20 withheld gives 120, a refund gives 80, other debts leave 100."""
    opening = replace(
        OPENING,
        cash=replace(OPENING.cash, tax_year=YEAR, tax=TaxYtd(irpef=Decimal(100))),
    )
    posting = ledger_entry("tax", account, Decimal(20)).model_copy(
        update={"remittance_code": code}
    )
    result = ResultBuilder(
        closing_irpef=Decimal(closing_irpef), ledger_entries=(posting,)
    ).build()

    assert validators.check_irpef_withheld_continuity(result, opening) == []


def test_irpef_ytd_includes_withholding_taken_in_from_an_earlier_employer() -> None:
    """30 of certified IRPEF enters YTD even without any ledger withholding."""
    decision = prior_decision(
        PriorTotals(taxable=Decimal(200), irpef_withheld=Decimal(30)), YEAR
    )
    assert decision is not None
    result = replace(
        ResultBuilder(closing_irpef=Decimal(30)).build(), decisions=(decision,)
    )

    assert validators.check_irpef_withheld_continuity(result, OPENING) == []


def test_an_entry_id_used_twice_is_named() -> None:
    """The repeated id is in the message."""
    entry = ledger_entry("base", AccountKind.CASH_EARNINGS, Decimal(1))
    result = ResultBuilder(ledger_entries=(entry, entry)).build()

    assert validators.check_ledger_entry_unique(result) == [
        ReconciliationViolation(
            InvariantCode.LEDGER_ENTRY_UNIQUE,
            "Duplicate ledger entry ID: 'e_base'",
        )
    ]
