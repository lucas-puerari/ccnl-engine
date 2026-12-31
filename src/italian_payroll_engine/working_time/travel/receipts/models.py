"""Documented meal limits and a mutually exclusive special mission allowance."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.travel.band.models import TravelAllowanceBand


class MonthlyMissionReceipts(BaseModel):
    """Domestic mission days first paid as receipts rather than a diaria."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    effective_from: date
    receipt_days: int = Field(ge=1)
    short_range_km: Decimal = Field(gt=0)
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
