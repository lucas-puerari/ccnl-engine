"""Workers whose overtime hour a CCNL computes apart from the others."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class HourlyVariants(BaseModel):
    """The hour of the workers on shifts and of the part-time ones.

    Autostrade art. 35: "per il personale turnista il divisore orario è
    fissato in 170"; the overtime hour holds 1/12 of the 13th and of the
    premio annuo, but for the part-time staff it is "la retribuzione
    mensile" alone over the divisor.

    Attributes:
        shift_divisor: Hourly divisor of a worker on shifts, when the event
            states one; ``None`` for the divisor of the others.
        part_time_monthly: Whether the overtime hour of a part-time worker
            leaves out ``TimeSupplements.hourly_base_yearly_payments``.
        provenance: Source of the rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    shift_divisor: Decimal | None = Field(default=None, gt=Decimal(0))
    part_time_monthly: bool = False
    provenance: RuleProvenance


class HourlyBaseElements(BaseModel):
    """Allowances of the hourly base the CCNL gives a rule of their own.

    Attributes:
        by_hour: Allowances paid by the hour whose rate enters the base (Edilizia
            ANCE art. 24 n. 3: "indennità territoriale di settore").
        hour_only: Allowances in the pay of the hour, not in the base of its
            maggiorazione (the same n. 4: the caposquadra, arts. 17 and 18 only).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    by_hour: tuple[str, ...] = ()
    hour_only: tuple[str, ...] = ()
