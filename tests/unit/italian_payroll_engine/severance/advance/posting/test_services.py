"""Items, ledger entries, and tax records for a TFR advance."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.events import TfrAdvanceEvent
from italian_payroll_engine.inputs import EmploymentPeriod, TfrFundBalance
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.severance.advance.posting.services import (
    advance_postings,
    tax_decision,
    tax_issues,
    tax_postings,
)
from italian_payroll_engine.severance.advance.tax.rules import AdvanceTax
from italian_payroll_engine.severance.settlement.gap.models import (
    _ADVANCE_NO_RULES,
    _REVALUATIONS_UNKNOWN,
)
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.severance.builders import settlement_context

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


@pytest.fixture
def context() -> RunContext:
    """Build a real run context for the posting tests.

    Returns:
        The January 2026 context of an ongoing worker taking a €100 advance.
    """
    return settlement_context(
        period=EmploymentPeriod(date(2020, 1, 1)),
        events=(TfrAdvanceEvent(date(2026, 1, 20), Decimal(100)),),
        tfr_fund=TfrFundBalance(2025, Decimal(1000), Decimal(0), Decimal(0)),
    )


def test_advance_payout_posts_one_item_under_the_severance_policy(
    context: RunContext,
) -> None:
    """The single €100 advance goes to the TFR settlement account, not to tax."""
    item, entry = advance_postings(context, "advance-1", Decimal(100))

    assert (item.quantity, item.amount) == (Decimal(1), Decimal(100))
    assert (entry.account, entry.amount) == (AccountKind.TFR_SETTLEMENT, Decimal(100))
    assert entry.pay_item_id == item.item_id == "advance-1"
    assert entry.policy_decision_id == "it/tfr/settlement"
    assert entry.remittance_code is None


@pytest.mark.parametrize(
    "tax",
    [
        pytest.param(AdvanceTax(Decimal(100), Decimal(23)), id="positive"),
        pytest.param(AdvanceTax(Decimal(100), Decimal(0)), id="nil"),
        pytest.param(AdvanceTax(gap=_REVALUATIONS_UNKNOWN), id="uncomputed"),
    ],
)
def test_only_positive_advance_tax_posts_to_severance_remittance(
    context: RunContext, tax: AdvanceTax
) -> None:
    """Only a withholding produces a separate-tax entry with F24 code 1012."""
    entries = tax_postings(context, "advance-1", tax)

    if tax.tax == Decimal(23):
        (entry,) = entries
        assert (entry.account, entry.amount) == (AccountKind.SEPARATE_TAX, Decimal(23))
        assert entry.pay_item_id == "advance-1"
        assert entry.policy_decision_id == "it/tfr/settlement"
        assert entry.remittance_code == "1012"
    else:
        assert entries == ()


@pytest.mark.parametrize(
    ("tax", "status", "reason", "amount"),
    [
        pytest.param(
            AdvanceTax(Decimal(100), Decimal(23), inputs={"taxable": Decimal(100)}),
            CalculationStatus.FINAL,
            "tfr_advance_taxed",
            Decimal(23),
            id="withheld",
        ),
        pytest.param(
            AdvanceTax(Decimal(100), Decimal(0), inputs={"taxable": Decimal(100)}),
            CalculationStatus.FINAL,
            "tfr_advance_taxed",
            Decimal(0),
            id="nil",
        ),
        pytest.param(
            AdvanceTax(gap=_REVALUATIONS_UNKNOWN),
            CalculationStatus.INCOMPLETE,
            "required_fact_missing",
            None,
            id="missing-fact",
        ),
    ],
)
def test_tax_decision_distinguishes_a_computed_amount_from_a_gap(
    context: RunContext,
    tax: AdvanceTax,
    status: CalculationStatus,
    reason: str,
    amount: Decimal | None,
) -> None:
    """The decision retains normalized inputs and does not turn nil into unknown."""
    decision = tax_decision(context, tax)

    assert (decision.status, decision.reason_code, decision.amount) == (
        status,
        reason,
        amount,
    )
    assert decision.inputs == tax.inputs


@pytest.mark.parametrize(
    ("rules_mode", "version"),
    [("identified", "2026.2"), ("unversioned", "2026"), ("absent", "2026")],
)
def test_tax_decision_cites_the_reference_income_rule_in_force(
    context: RunContext, rules_mode: str, version: str
) -> None:
    """Only missing identity falls back to the year; a rule still gives a source."""
    year = context.contract.year_rules
    rules = present(year.tfr_settlement)
    source = present(present(rules.reference_income.provenance).location)
    tax = AdvanceTax(Decimal(100), Decimal(23))
    if rules_mode == "unversioned":
        rules = rules.model_copy(update={"ruleset": None})
    if rules_mode == "absent":
        tax = AdvanceTax(gap=_ADVANCE_NO_RULES)
    year = year.model_copy(
        update={"tfr_settlement": None if rules_mode == "absent" else rules}
    )
    context = replace(context, contract=replace(context.contract, year_rules=year))

    decision = tax_decision(context, tax)

    assert decision.rule == "tax/2026/tfr-settlement:reference_income"
    assert decision.rule_version == version
    assert decision.source == (None if rules_mode == "absent" else source)


@pytest.mark.parametrize(
    ("tax", "issue_details"),
    [
        pytest.param(AdvanceTax(Decimal(1), Decimal(0)), None, id="computed-nil"),
        pytest.param(
            AdvanceTax(gap=_REVALUATIONS_UNKNOWN),
            ("tfr_advance_tax_required_fact_missing", "revaluations", IssueCause.FACT),
            id="missing-fact",
        ),
        pytest.param(
            AdvanceTax(gap=_ADVANCE_NO_RULES),
            ("tfr_advance_tax_rule_not_in_bundle", None, IssueCause.RULE),
            id="missing-rule",
        ),
    ],
)
def test_only_a_gap_reports_an_incomplete_severance_tax_issue(
    tax: AdvanceTax, issue_details: tuple[str, str | None, IssueCause] | None
) -> None:
    """The issue exposes which fact or rule prevented the advance withholding."""
    issues = tax_issues(tax)

    if issue_details is None:
        assert issues == ()
    else:
        (issue,) = issues
        assert issue.status is CalculationStatus.INCOMPLETE
        assert issue.capability == "termination_tfr"
        assert (issue.code, issue.fact, issue.cause) == issue_details
        assert issue.blocks
