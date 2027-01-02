"""An annual attendance award and the certified days that price it."""

from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class AnnualAttendance(BaseModel):
    """Certified disjoint counts of actual and equivalent days in the award year."""

    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)

    worked_days: int = Field(ge=0, le=366)
    protected_days: int = Field(ge=0, le=366)

    @model_validator(mode="after")
    def _within_year(self) -> Self:
        """Reject a sum that cannot fit within the longest possible year.

        Returns:
            The certified attendance counts.

        Raises:
            ValueError: When the sum exceeds 366.
        """
        if self.worked_days + self.protected_days > 366:
            msg = "annual attendance days cannot exceed 366 in total"
            raise ValueError(msg)
        return self


class AttendanceAward(BaseModel):
    """A gross annual sum adjusted per eligible day and constrained to a range.

    The award year ends with the month before ``pay_month``.

    Attributes:
        at_exit: Source of the right of a worker whose employment ends: the
            last pay holds the award of the year running at the exit or, in
            ``pay_month``, of the year just ended, with the same arithmetic.
            ``None`` pays the award in its month only.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    pay_month: int = Field(ge=1, le=12)
    effective_from: date
    target_days: int = Field(ge=1, le=366)
    maximum_days: int = Field(ge=1, le=366)
    target_amount: Decimal = Field(gt=0)
    daily_adjustment: Decimal = Field(gt=0)
    tfr_relevant: bool
    at_exit: RuleProvenance | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        """Validate the upper bound against the target.

        Returns:
            The award clause.

        Raises:
            ValueError: When the maximum precedes the target.
        """
        if self.maximum_days < self.target_days:
            msg = "the maximum attendance cannot be below the target"
            raise ValueError(msg)
        return self

    def amount(
        self,
        attendance: AnnualAttendance,
        day_share: Decimal = Decimal(1),
        hours_per_day_share: Decimal = Decimal(1),
    ) -> Decimal:
        """Price actual and protected days together.

        Round each prorated day threshold to a whole day, with halves up.
        The target amount follows annual time; each day of variation follows
        only the hours of an attended day.

        Returns:
            The nonnegative amount up to the maximum award.
        """
        target = (self.target_days * day_share).to_integral_value(
            rounding=ROUND_HALF_UP
        )
        ceiling = (self.maximum_days * day_share).to_integral_value(
            rounding=ROUND_HALF_UP
        )
        eligible = min(
            ceiling, Decimal(attendance.worked_days + attendance.protected_days)
        )
        return max(
            Decimal(0),
            (
                self.target_amount * day_share
                + (eligible - target) * self.daily_adjustment
            )
            * hours_per_day_share,
        )
