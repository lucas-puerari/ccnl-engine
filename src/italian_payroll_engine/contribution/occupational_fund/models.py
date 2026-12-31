"""Mandatory occupational fund contributions specified by an agreement."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class OccupationalFund(BaseModel):
    """Rates on actual contributable pay, separate from the INPS minimum.

    Attributes:
        pension_employer: Employer pension rate before the age limit.
        pension_employee: Worker pension rate before the age limit.
        injury_employer: Employer injury rate at every age.
        injury_employee: Worker injury rate at every age.
        tfr_employer: Employer TFR fund rate at every age.
        surcharge: Employer surcharge on all fund contributions.
        pension_until_age: Age at whose birthday pension contributions stop.
        categories: Covered categories, or all if empty.
        required_role: Caller declaration of fund membership, if required.
        provenance: Located source of the rates, when supplied.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    pension_employer: Decimal = Field(ge=0, le=1)
    pension_employee: Decimal = Field(ge=0, le=1)
    injury_employer: Decimal = Field(ge=0, le=1)
    injury_employee: Decimal = Field(ge=0, le=1)
    tfr_employer: Decimal = Field(ge=0, le=1)
    surcharge: Decimal = Field(ge=0, le=1)
    pension_until_age: int = Field(gt=0)
    categories: frozenset[WorkerCategory] = frozenset()
    required_role: str | None = None
    provenance: RuleProvenance | None = None
