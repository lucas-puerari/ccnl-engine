"""The separate tax of the arrears of a run, net of its contributions.

The contributions the worker pays by law "non concorrono a formare il
reddito" (art. 51 c. 2 lett. a TUIR), and the income taxed separately is
employment income too: the Certificazione Unica states the "emolumenti
arretrati [...] soggetti a tassazione separata, al netto dei contributi
previdenziali e assistenziali a carico del dipendente" (AdE, istruzioni CU
2026, punti 511-516, p. 43).  A sum paid once because of the termination
is taxed "al netto dei contributi obbligatori dovuti per legge" (art. 19
c. 2 TUIR).

The run knows its contributions only after its events: each arrears takes
its part of the employee INPS of the pay taxed apart, with the additional
1% and the IVS ceiling of the run in it, and that part is out of the
ordinary taxable.  What is left belongs to the notice indemnity.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.ledger.models import AccountKind
from italian_payroll_engine.ledger.remittance.models import ARREARS_WITHHOLDING
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.pay_item.services import _make_entry
from italian_payroll_engine.withholding.agent.rules import (
    not_withholding_agent_decision,
)

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.period.context.services import RunContext
    from italian_payroll_engine.variable_pay.arrears.models import ApartArrears

__all__ = ["ArrearsTax", "arrears_tax"]

_KIND = "contract_renewal_arrears"
_ZERO = Decimal(0)


@dataclass(frozen=True)
class ArrearsTax:
    """The separate tax of the arrears of a run.

    Attributes:
        entries: The tax withheld on each.
        decisions: The decision of each.
        inps: Employee INPS that reduced their taxable.
    """

    entries: tuple[LedgerEntry, ...] = ()
    decisions: tuple[CalculationDecision, ...] = ()
    inps: Decimal = _ZERO


def _shares(
    arrears: tuple[ApartArrears, ...], inps: Decimal, base: Decimal
) -> list[Decimal]:
    """Split ``inps`` over ``arrears``, in proportion to their gross.

    Args:
        arrears: The arrears taxed apart.
        inps: Employee INPS of the whole pay taxed apart.
        base: The whole pay taxed apart, the notice indemnity included.

    Returns:
        The part of each; those of a base all of arrears add up to ``inps``.
    """
    shares, gross, given = [], _ZERO, _ZERO
    for part in arrears:
        gross += part.gross
        share = money(inps * gross / base) - given if base else _ZERO
        shares.append(share)
        given += share
    return shares


def arrears_tax(
    ctx: RunContext, arrears: tuple[ApartArrears, ...], inps: Decimal, base: Decimal
) -> ArrearsTax:
    """Return the separate tax of the arrears of the run.

    Args:
        ctx: Context of the run.
        arrears: The arrears taxed apart, in the order of their events.
        inps: Employee INPS of the pay the run taxes apart.
        base: The pay the run taxes apart, notice indemnity included.

    Returns:
        The entry and decision of each; no tax without a rate, and a nil
        decision for an employer that is not a withholding agent.
    """
    entries: list[LedgerEntry] = []
    decisions: list[CalculationDecision] = []
    shares = _shares(arrears, inps, base)
    remaining_deductions: dict[str, Decimal] = {}
    for part, share in zip(arrears, shares, strict=True):
        taxable = part.gross - share
        inputs = {
            **part.decision.inputs,
            "employee_inps": share,
            "taxable": taxable,
        }
        if not ctx.withholding_agent:
            decisions.append(
                not_withholding_agent_decision(_KIND, ctx.fiscal_year, inputs)
            )
            continue
        if part.rate is None:
            decisions.append(replace(part.decision, inputs=inputs))
            continue
        gross_tax = money(taxable * part.rate)
        unused = part.unused_deductions or _ZERO
        if part.deduction_group is not None:
            unused = remaining_deductions.setdefault(part.deduction_group, unused)
            remaining_deductions[part.deduction_group] = max(unused - gross_tax, _ZERO)
        tax = max(gross_tax - unused, _ZERO)
        entries.append(
            _make_entry(
                f"sep_tax_{part.item_id}",
                part.item_id,
                _KIND,
                ctx.cp,
                ctx.contract.tctx.payment,
                AccountKind.SEPARATE_TAX,
                tax,
                policy_id=part.policy_id,
                remittance_code=ARREARS_WITHHOLDING,
            )
        )
        decisions.append(replace(part.decision, inputs=inputs, amount=tax))
    return ArrearsTax(tuple(entries), tuple(decisions), sum(shares, _ZERO))
