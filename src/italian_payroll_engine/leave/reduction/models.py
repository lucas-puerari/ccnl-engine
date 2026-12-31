"""The clause of a banked reduction of the working time."""

from __future__ import annotations

from decimal import Decimal  # noqa: TC003

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001


class ScheduleReduction(BaseModel):
    """Annual credit replacing the ordinary election for a certified schedule."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    annual_hours: Decimal = Field(gt=0)
    provenance: RuleProvenance


class BankedReduction(BaseModel):
    """Annual hours, with an optional temporary mandatory bank election.

    The two election roles declare the worker's choice for the year. During
    the mandatory period the fund-adjusted figure applies regardless of choice.
    A rule with ``skip_wholly_unpaid_month`` credits no hours for a month
    with no paid working day.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    annual_hours: Decimal = Field(gt=0)
    excluded_weeks: tuple[Decimal, ...] = ()
    mandatory_from: int = Field(ge=1900)
    mandatory_through: int = Field(ge=1900)
    mandatory_hours: Decimal = Field(ge=0)
    skip_wholly_unpaid_month: bool = False
    weekly_role: str
    bank_role: str
    schedules: dict[str, ScheduleReduction] = {}
    provenance: RuleProvenance
