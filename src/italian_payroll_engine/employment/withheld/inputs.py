"""Sums the payslip withholds on a title of the worker.

The facts the employment and the request of a run have in common: both
inherit them, by name, so a new one is stated here once.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.employment.fact.inputs import FEATURE
from italian_payroll_engine.personal_withholding.inputs import (
    PersonalWithholding,
    check_personal_withholdings,
)
from italian_payroll_engine.withholding.assistance.inputs import Form730Settlement

__all__ = ["WithheldSums"]


@dataclass(frozen=True, kw_only=True)
class WithheldSums:
    """Garnishments, union dues and tax returns settled on the payslip.

    Attributes:
        personal_withholdings: Garnishments, assignments and advances.
        union_dues_from: First month of the union delegation.
        union_dues_amount: The monthly amount agreed in place of the CCNL share,
            updated by the caller.
        tax_returns: The 730-4 statements the payslips settle.
    """

    personal_withholdings: tuple[PersonalWithholding, ...] = ()
    union_dues_from: date | None = None
    union_dues_amount: Decimal | None = None
    tax_returns: tuple[Form730Settlement, ...] = ()

    def __post_init__(self) -> None:
        """Check the withholdings and the tax returns and keep them as tuples."""
        withholdings = check_personal_withholdings(
            self.personal_withholdings, "Employment.personal_withholdings"
        )
        object.__setattr__(self, "personal_withholdings", withholdings)
        returns = tuple_of(
            self.tax_returns,
            "Employment.tax_returns",
            items_of_type(Form730Settlement, feature=FEATURE),
            feature=FEATURE,
        )
        object.__setattr__(self, "tax_returns", returns)
