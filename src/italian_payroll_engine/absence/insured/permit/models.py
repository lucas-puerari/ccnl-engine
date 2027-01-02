"""What INPS pays of a medical permit and of a marriage leave.

L. 106/2025 art. 2 gives ten hours a year for visits, tests and treatment to
the worker with an oncological, disabling or chronic illness of at least 74%
and to the parent of a minor with one, paid as sickness: 66.66% of the average
daily pay over the hours of a day (INPS circ. 152/2025 par. 3).

The assegno per congedo matrimoniale is seven days of pay, owed by INPS to
the operai of industry and craft for a leave of eight consecutive days (INPS
msg. 2951/2023).  The employer advances both and offsets them against the
contributions.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "MarriageLeaveHours",
    "MarriageLeaveRates",
    "MarriageLeaveRules",
    "MedicalPermitRates",
    "MedicalPermitRules",
]

type _Share = Annotated[Decimal, Field(ge=Decimal(0), le=Decimal(1))]


class MedicalPermitRates(BaseModel):
    """The INPS indemnity of the hours of L. 106/2025 art. 2.

    Attributes:
        indemnity_rate: Share of the average daily pay, 66.66%.
        yearly_hours: Hours a year for each person ill, 10.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indemnity_rate: _Share
    yearly_hours: int = Field(ge=1)
    provenance: RuleProvenance


class MedicalPermitRules(BaseModel):
    """What a CCNL adds to the hours of L. 106/2025 art. 2.

    Attributes:
        integration_rate: Share of the gross pay of the hours the employer
            tops the indemnity up to (Metalmeccanica Federmeccanica Titolo VII
            art. 12: "fino al raggiungimento della normale retribuzione");
            zero for a CCNL that adds nothing.
        from_day: The first day of the clause, ``None`` when it is in force as
            long as the law (Confapi: the renewal of 4 June 2026).
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    integration_rate: _Share
    from_day: date | None = None
    provenance: RuleProvenance


class MarriageLeaveRates(BaseModel):
    """The INPS allowance of the marriage leave.

    Attributes:
        paid_days: Days of pay INPS owes, 7.
        month_days: Days the pay of a month is divided by for one of them, 26:
            the eight consecutive days hold seven beside a Sunday, whatever
            the CCNL divides an absence by (Logistica: 22).
        categories: Categories it is owed to, the operai.
        sectors: INPS sectors of the employers whose workers it is owed to,
            industry and craft.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    paid_days: int = Field(ge=1)
    month_days: int = Field(ge=1)
    categories: tuple[WorkerCategory, ...] = Field(min_length=1)
    sectors: tuple[TaxSector, ...] = Field(min_length=1)
    provenance: RuleProvenance


class MarriageLeaveHours(BaseModel):
    """The hours a marriage leave is paid in place of the month.

    Attributes:
        hours: Hours owed at full time, for the whole leave.
        categories: Categories the clause is of; every apprentice has it too.
        excluded_subsectors: Sub-sectors with a clause that pays the month.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal = Field(gt=0)
    categories: tuple[WorkerCategory, ...] = Field(min_length=1)
    excluded_subsectors: tuple[str, ...] = ()
    provenance: RuleProvenance


class MarriageLeaveRules(BaseModel):
    """How a CCNL of industry or craft pays the marriage leave.

    Attributes:
        net_basis: Whether the employer keeps the net pay whole (Metalmeccanica
            Federmeccanica Titolo VI art. 3: "fino al raggiungimento del
            normale trattamento economico complessivo netto"): the allowance,
            free of contributions, then stands for a higher gross pay.
        paid_hours: Hours of the leave a worker paid by the hour is owed, at the
            hour of the premiums of the CCNL (Edilizia ANCE Art. 28: "diritto
            al trattamento economico di cui al punto 3) dell'art. 24 per 104
            ore"), in proportion for a part-timer; ``None`` for a CCNL that
            keeps the monthly pay.
        hours_in_month: Whether the hours of the leave of a worker paid by the
            hour are among his ordinary hours (Edilizia cooperative Art. 68:
            "equiparate alle ore di lavoro normale contrattuale"): the allowance
            takes the place of a part of their pay.
        month_hours: The hours of the leave a worker paid by the month is owed
            (Tessile-moda artigianato art. 64, 80); ``None`` when the month runs on.
        after_probation: Categories whose leave the CCNL pays only after the
            probation (Telecomunicazioni art. 32 c. 5): in it, what INPS owes alone.
        after_probation_subsectors: Sub-sectors where the condition applies to
            all covered workers (Tessile/Moda art. 64); ``None`` selects the
            default sub-sector when none is stated.
        provenance: The clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    net_basis: bool
    paid_hours: Decimal | None = Field(default=None, gt=0)
    hours_in_month: bool = False
    month_hours: MarriageLeaveHours | None = None
    after_probation: tuple[WorkerCategory, ...] = ()
    after_probation_subsectors: tuple[str | None, ...] = ()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_hours(self) -> Self:
        if self.hours_in_month and self.paid_hours is not None:
            msg = "a marriage leave has paid_hours or its hours_in_month, not both"
            raise ValueError(msg)
        return self
