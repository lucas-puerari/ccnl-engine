"""The pay item, the entries and the tax decision of an advance on the TFR."""

from __future__ import annotations

from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import (
    CalculationDecision,
    CalculationIssue,
    CalculationStatus,
)
from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import SEVERANCE_WITHHOLDING
from italian_payroll_engine.pay_item.facade import TfrAdvanceItem
from italian_payroll_engine.pay_item.services import _make_entry, _require_resolution
from italian_payroll_engine.severance.advance.inputs import FEATURE
from italian_payroll_engine.severance.settlement.decision.services import (
    _location,
    _ruleset_name,
)

if TYPE_CHECKING:
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.severance.advance.tax.rules import AdvanceTax

__all__ = [
    "ADVANCE_TAXED",
    "advance_postings",
    "tax_decision",
    "tax_issues",
    "tax_postings",
]

#: Reason of the decision of the tax withheld on an advance.
ADVANCE_TAXED = "tfr_advance_taxed"
_KIND = "tfr_advance_item"


def _entry(
    ctx: RunContext,
    entry_id: str,
    evt_id: str,
    line: tuple[AccountKind, Decimal, str | None],
) -> LedgerEntry:
    account, amount, code = line
    policy = _require_resolution(ctx.resolver, _KIND, ctx.policy_context).policy_id
    return _make_entry(
        entry_id,
        evt_id,
        _KIND,
        ctx.cp,
        ctx.contract.tctx.payment,
        account,
        amount,
        policy_id=policy,
        remittance_code=code,
    )


def advance_postings(
    ctx: RunContext, evt_id: str, amount: Decimal
) -> tuple[TfrAdvanceItem, LedgerEntry]:
    """Return the item of an advance and its entry.

    Returns:
        The item and its ``tfr_settlement`` entry.
    """
    item = TfrAdvanceItem(
        item_id=evt_id,
        competence_period=ctx.cp,
        payment_date=ctx.contract.tctx.payment,
        quantity=Decimal(1),
        amount=amount,
    )
    line = (AccountKind.TFR_SETTLEMENT, amount, None)
    return item, _entry(ctx, f"tfr_advance_{evt_id}", evt_id, line)


def tax_postings(
    ctx: RunContext, evt_id: str, tax: AdvanceTax
) -> tuple[LedgerEntry, ...]:
    """Return the entry of the separate tax of an advance.

    Returns:
        One ``separate_tax`` entry; none when the tax is not computed or nil.
    """
    if not tax.tax:
        return ()
    line = (AccountKind.SEPARATE_TAX, tax.tax, SEVERANCE_WITHHOLDING)
    return (_entry(ctx, f"sep_tax_{evt_id}", evt_id, line),)


def tax_decision(ctx: RunContext, tax: AdvanceTax) -> CalculationDecision:
    """Return the decision of the separate tax of an advance.

    Returns:
        A final ``tfr_advance_taxed`` decision with the tax, or an incomplete
        one with the reason of the gap.
    """
    year_rules = ctx.contract.year_rules
    rules = year_rules.tfr_settlement
    final = tax.gap is None
    return CalculationDecision(
        capability=FEATURE,
        status=CalculationStatus.FINAL if final else CalculationStatus.INCOMPLETE,
        reason_code=ADVANCE_TAXED if tax.gap is None else tax.gap.reason,
        rule=f"{_ruleset_name(ctx)}:reference_income",
        rule_version=(
            str(year_rules.year)
            if rules is None or rules.ruleset is None
            else rules.ruleset.version
        ),
        inputs=tax.inputs,
        source=None if rules is None else _location(rules.reference_income.provenance),
        amount=tax.tax,
    )


def tax_issues(tax: AdvanceTax) -> tuple[CalculationIssue, ...]:
    """Return the issue of an advance paid without its tax.

    Returns:
        One incomplete issue with the gap; none when the tax is computed.
    """
    if tax.gap is None:
        return ()
    return (
        CalculationIssue(
            code=f"tfr_advance_tax_{tax.gap.reason}",
            message=f"the advance is paid without its tax: {tax.gap.message}",
            status=CalculationStatus.INCOMPLETE,
            fact=tax.gap.fact,
            capability=FEATURE,
            cause=tax.gap.cause,
        ),
    )
