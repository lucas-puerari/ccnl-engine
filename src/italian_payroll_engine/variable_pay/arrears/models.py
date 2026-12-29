"""The arrears a run taxes apart, until its contributions are known."""

from __future__ import annotations

from dataclasses import dataclass, replace
from typing import TYPE_CHECKING

from italian_payroll_engine.decision.models import CalculationStatus

if TYPE_CHECKING:
    from decimal import Decimal

    from italian_payroll_engine.decision.models import CalculationDecision

__all__ = ["ApartArrears"]


@dataclass(frozen=True)
class ApartArrears:
    """Arrears taxed separately, as their event leaves them.

    Attributes:
        item_id: Pay item of the arrears.
        gross: Amount before the employee contributions.
        rate: Rate of the separate taxation, ``None`` when unknown.
        unused_deductions: Deductions of art. 21 c. 4 TUIR that reduce the
            tax, ``None`` when not declared.
        policy_id: Policy decision the tax entry records.
        decision: Decision of the event, completed with the tax.
    """

    item_id: str
    gross: Decimal
    rate: Decimal | None
    unused_deductions: Decimal | None
    policy_id: str
    decision: CalculationDecision
    deduction_group: str | None = None

    def at_rate(
        self,
        rate: Decimal | None,
        source: str,
        unused: Decimal | None = None,
        *,
        final: bool,
    ) -> ApartArrears:
        """Return the arrears with the rate they are taxed at.

        Args:
            rate: Rate of the separate taxation, ``None`` when unknown.
            source: Where the rate comes from.
            unused: Unused deductions declared, ``None`` for none stated.
            final: Whether the rate settles the taxation of the arrears.

        Returns:
            The arrears unchanged without a rate.
        """
        if rate is None:
            return self
        inputs = {
            **self.decision.inputs,
            "separate_tax_rate": rate,
            "rate_source": source,
            **({} if unused is None else {"unused_deductions": unused}),
        }
        status = CalculationStatus.FINAL if final else self.decision.status
        return replace(
            self,
            rate=rate,
            unused_deductions=unused,
            decision=replace(self.decision, inputs=inputs, status=status),
        )
