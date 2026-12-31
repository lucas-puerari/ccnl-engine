"""Documented meal limits and a mutually exclusive special mission allowance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand


class MonthlyMissionReceipts(BaseModel):
    """Domestic mission days paid as receipts rather than a diaria.

    A month within ``receipt_days`` is paid on receipts. Past them the diaria
    covers every day, but for the categories of ``always_for`` the first
    ``receipt_days`` stay on receipts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective_from: date
    receipt_days: int = Field(ge=1)
    always_for: tuple[WorkerCategory, ...] = ()
    short_range_km: Decimal = Field(gt=0)
    provenance: RuleProvenance


class MissionLimit(BaseModel):
    """Maximum consecutive days paid at one mission location and its source."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    days: int = Field(ge=1)
    provenance: RuleProvenance


class MissionExpenses(BaseModel):
    """Caps on daily meal receipts and a daily amount when facilities are absent.

    ``meal_caps`` uses the duration of the mission to choose a cap, not to
    impute a receipt. ``special_daily`` applies to an approved special trip
    in place of its receipts.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    meal_caps: tuple[TravelAllowanceBand, ...] = ()
    special_daily: TimeSeries
    continuous_limit: MissionLimit | None = None
