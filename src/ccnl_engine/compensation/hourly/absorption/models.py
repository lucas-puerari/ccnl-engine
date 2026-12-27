"""Clause of the annual rests absorbed by a shift of a shorter week."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["ShiftAbsorption"]


class ShiftAbsorption(BaseModel):
    """Hours of rest a week of these shifts takes off the percentage.

    Edilizia cooperative Art. 47: shifts of six hours on six days are paid as
    the whole week "con assorbimento dei riposi annui [...] (1/52 dell'entità
    annua dei riposi per ogni settimana di lavoro a turno)".

    Attributes:
        role: Role code (``Employment.roles``) of who works these shifts.
        yearly_hours: Hours of rest of a year (Art. 46 bis: 88).
        weekly_hours: Hours of these shifts in a week (Art. 47: six times six).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str
    yearly_hours: Decimal = Field(gt=0)
    weekly_hours: Decimal = Field(gt=0)
