"""Sick pay a CCNL sets by the number of the sick day in the calendar year.

ANASTE art. 62 (CCNL of 9 October 2026, PDF p. 60).
"""

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

__all__ = ["YearBandPay"]


class YearBandPay(BaseModel):
    """The integration by the sick days of the year, every illness summed.

    A case the clause exempts (a hospital stay with the days after it, a day
    hospital, a serious illness) is paid in full and its waiting days are out
    of ``waiting_days``.

    Attributes:
        first_days: Sick days of the calendar year paid at ``first_rate``.
        first_rate: Their share of the daily pay; every later day has it all.
        waiting_days: Waiting days of the calendar year the employer pays.
        year_days: Sick days of the calendar year INPS pays, the others
            having no integration ("esclusivamente per le giornate per le
            quali l'INPS riconosca l'indennità").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    first_days: int = Field(ge=1)
    first_rate: Decimal = Field(gt=0, lt=1)
    waiting_days: int = Field(ge=1)
    year_days: int = Field(ge=1)
