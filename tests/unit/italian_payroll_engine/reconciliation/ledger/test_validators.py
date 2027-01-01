"""What each ledger invariant reports when a run breaks it."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.contribution.results import (
    ContributionBreakdown,
    ContributionComponent,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.reconciliation.ledger import validators
from italian_payroll_engine.reconciliation.types import (
    InvariantCode,
    ReconciliationViolation,
)
from tests.unit.italian_payroll_engine.reconciliation.builders import (
    OPENING,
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
