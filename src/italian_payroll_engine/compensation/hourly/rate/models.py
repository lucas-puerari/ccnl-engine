"""Hourly rates selected by role and level, and their rise in some sub-sectors."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["HourlyRate", "PrintedHour", "RoleMinimum", "SubsectorRise"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class HourlyRate(BaseModel):
    """All-inclusive hourly rate for a caller-selected role and level.

    The rate is used only when the caller states ``role`` in the worker's
    roles. The rate series carries the validity and source of each amount.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str
    level: str
    rate: TimeSeries


class RoleMinimum(BaseModel):
    """Use a reference level's hourly base and selected allowances by housing.

    Monthly allowances named separately use the role divisor without a share.
    Other allowances of the worker keep their original monthly amounts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    roles: frozenset[str] = Field(min_length=1)
    category: WorkerCategory
    reference_level: str
    reference_divisor: Decimal = Field(gt=0)
    divisor: Decimal = Field(gt=0)
    weekly_hours: Decimal = Field(gt=0)
    holiday_hours: Decimal = Field(gt=0)
    share: Decimal = Field(gt=0, le=1)
    lodged_share: Decimal = Field(gt=0, le=1)
    shared_allowances: frozenset[str]
    undivided_allowances: frozenset[str]
    provenance: RuleProvenance
    divisor_provenance: RuleProvenance


class SubsectorRise(BaseModel):
    """A rise of the selected hourly rates in some sub-sectors.

    Pubblici esercizi art. 164 c. 4: "Il personale extra assunto negli
    stabilimenti balneari [...] ha diritto alla retribuzione maggiorata del
    20 per cento".

    Attributes:
        subsectors: Codes of the sub-sectors (``EmployerProfile.subsector``).
        rate: Share of the hourly rate added to it, the elements the caller
            states on top included.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    subsectors: tuple[str, ...] = Field(min_length=1)
    rate: Decimal = Field(gt=_ZERO, le=_ONE)
    provenance: RuleProvenance


class PrintedHour(BaseModel):
    """The hour a CCNL prints in cents, paid as printed on the hours.

    Edilizia ANCE, Allegato A: beside the monthly minimi a "tabella dei minimi
    di paga base oraria", 7,56 for 1.307,31 / 173.

    Attributes:
        allowances: Codes of the allowances printed so beside the base salary.
        provenance: Source of the table.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    allowances: tuple[str, ...] = ()
    provenance: RuleProvenance
