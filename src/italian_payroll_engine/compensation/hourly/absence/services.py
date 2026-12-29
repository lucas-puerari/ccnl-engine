"""The Cassa Edile accrual of a pay period without any hour worked.

The Allegato on the withholdings of the edilizia CCNLs nets the gross
percentage accrued with the Cassa Edile by a conventional rate (14.2% of
the 18.5%), point 4 excepted: "Il sistema convenzionale previsto dai punti
precedenti non si applica per i periodi di paga nei quali non vi sia
retribuzione diretta a carico del datore di lavoro per lavoro prestato per
l'intero periodo (malattia e infortunio). Pertanto in tali casi le imposte
ed i contributi effettivi sugli accantonamenti sono detratti dall'impresa
dagli accantonamenti stessi." (cooperative Allegato C, artigianato
Allegato B).

In such a run the absence handlers name each accrual (as
:mod:`~italian_payroll_engine.fund.contractual.end_sum.services` does for its sum) in
the
decision of its percentage (:data:`~.handlers.ACCRUAL_ITEM`); once the run knows its
contributions and IRPEF, :func:`attribute_accruals` sets the accrual to the
gross percentage less its real share of them, and the worker's net pay
keeps the rest.  The share is pro rata (maintainer decision of 2026-12-07,
Allegato point 4 modelled literally):

- contributions: the gross times the employee contributions of the run
  over their base;
- IRPEF: the gross less its contributions, times the IRPEF of the period
  over its taxable income.  The IRPEF is the period's figure of the
  cumulative method, before the cap on the pay left; a refund attributes
  nothing.  The regional and municipal surtaxes withheld in the year are
  those of the income of the year before, never a tax on the accrual.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.compensation.hourly.absence.handlers import ACCRUAL_ITEM
from italian_payroll_engine.pay_item.rounding.policies import money
from italian_payroll_engine.types import FrozenDict

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationDecision
    from italian_payroll_engine.ledger.models import LedgerEntry
    from italian_payroll_engine.pay_item.facade import PayItem

__all__ = ["AttributedAccruals", "RunWithholdings", "attribute_accruals"]

_ZERO = Decimal(0)


@dataclass(frozen=True)
class RunWithholdings:
    """The employee contributions and the IRPEF of a run with their bases.

    Attributes:
        contribution_base: INPS base of the run.
        employee_contributions: Employee INPS contributions of the run.
        taxable: IRPEF taxable income of the period.
        irpef: IRPEF of the period, negative for a refund.
    """

    contribution_base: Decimal
    employee_contributions: Decimal
    taxable: Decimal
    irpef: Decimal

    def shares(self, gross: Decimal) -> tuple[Decimal, Decimal]:
        """Return the contributions and the IRPEF a ``gross`` amount bears.

        Returns:
            The share of the employee contributions and of the IRPEF, each
            to the cent; zero on a zero base or taxable and on a refund.
        """
        contributions = _ZERO
        if self.contribution_base > _ZERO:
            contributions = money(
                gross * self.employee_contributions / self.contribution_base
            )
        irpef = _ZERO
        if self.taxable > _ZERO and self.irpef > _ZERO:
            irpef = money((gross - contributions) * self.irpef / self.taxable)
        return contributions, irpef


@dataclass(frozen=True)
class AttributedAccruals:
    """Decisions, pay items and ledger entries of a run, accruals set.

    Attributes:
        decisions: The decisions, each one naming an accrual completed with
            the shares and the accrual.
        items: The pay items, each accrual at its real amount.
        entries: The ledger entries, each accrual at its real amount.
    """

    decisions: tuple[CalculationDecision, ...]
    items: tuple[PayItem, ...]
    entries: tuple[LedgerEntry, ...]


def _accrual(
    decision: CalculationDecision, run: RunWithholdings
) -> tuple[str, Decimal, CalculationDecision] | None:
    """Return the accrual a decision names, its real amount and decision.

    Returns:
        The accrual item id, the gross percentage less its shares (never
        below zero) and the decision with them; ``None`` for a decision
        that names no accrual.
    """
    item_id = decision.inputs.get(ACCRUAL_ITEM)
    if not isinstance(item_id, str):
        return None
    gross = decision.amount or _ZERO
    contributions, irpef = run.shares(gross)
    accrual = max(_ZERO, gross - contributions - irpef)
    inputs = FrozenDict({
        **decision.inputs,
        "withholdings": "real",
        "employee_contributions": contributions,
        "irpef": irpef,
        "accrual": accrual,
    })
    return item_id, accrual, replace(decision, inputs=inputs)


def attribute_accruals(
    decisions: tuple[CalculationDecision, ...],
    items: tuple[PayItem, ...],
    entries: tuple[LedgerEntry, ...],
    run: RunWithholdings,
) -> AttributedAccruals:
    """Set each accrual a decision names to the gross less its withholdings.

    Args:
        decisions: Decisions of the events of the run.
        items: Pay items of the events.
        entries: Ledger entries of the events.
        run: Contributions and IRPEF of the run.

    Returns:
        ``decisions``, ``items`` and ``entries`` with every named accrual,
        its pay item and its ledger entry at the real amount.
    """
    real: dict[str, Decimal] = {}
    updated: list[CalculationDecision] = []
    for decision in decisions:
        found = _accrual(decision, run)
        if found is None:
            updated.append(decision)
            continue
        item_id, amount, completed = found
        real[item_id] = amount
        updated.append(completed)
    return AttributedAccruals(
        tuple(updated),
        tuple(
            i.model_copy(update={"amount": real[i.item_id]}) if i.item_id in real else i
            for i in items
        ),
        tuple(
            e.model_copy(update={"amount": real[e.source_item_id]})
            if e.source_item_id in real
            else e
            for e in entries
        ),
    )
