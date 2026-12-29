"""The fields every pay item shares, with its voce."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.pay_item.selection.policies import (
    CompetencePeriod,
    PolicyDecision,
)
from italian_payroll_engine.pay_item.voce.models import VoceView

__all__ = ["PayItemBase"]


class PayItemBase(VoceView, BaseModel):
    """Common fields shared by all PayItem variants, with their voce."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    item_id: str
    competence_period: CompetencePeriod
    payment_date: date
    quantity: Decimal = Field(ge=Decimal(0))
    amount: Decimal
    source: str = ""
    attributes: tuple[tuple[str, str], ...] = ()
    policy_decision: PolicyDecision | None = None
