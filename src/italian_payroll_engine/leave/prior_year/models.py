"""The CCNL clause of a daily allowance on the ferie taken."""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["PriorYearFerieAllowance"]


class PriorYearFerieAllowance(BaseModel):
    """Allowance of a day of ferie, from variable pay of the calendar year before.

    Funzioni locali 2025-2027 art. 30 c. 1-bis: the shift, external service and
    working conditions allowances "complessivamente percepite dal dipendente
    nell'anno (01/01-31/12) diviso per 12 e diviso per 26", paid "solo nel caso
    in cui il valore calcolato [...] risulti almeno pari ad euro 3".

    Attributes:
        divisor: Divisor of the yearly total that gives a day (12 x 26).
        minimum: Daily value in EUR below which nothing is paid.
        valid_from: First day of the clause.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    divisor: Decimal = Field(gt=0)
    minimum: Decimal = Field(default=Decimal(0), ge=0)
    valid_from: date
    provenance: RuleProvenance
