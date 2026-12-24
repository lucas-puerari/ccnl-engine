"""Where the banked overtime hours are kept, and when those left are paid."""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, model_validator

from ccnl_engine.leave.deadline.models import PermitDeadline
from ccnl_engine.leave.types import LeaveBucket
from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["OvertimeBank"]

_DECEMBER = 12


class OvertimeBank(BaseModel):
    """The account of the banked overtime hours (``OvertimeEvent.banked``).

    Attributes:
        bucket: Bucket the hours accrue to in the year they are worked: one
            of the permits, whose use and deadline they share
            (Unionmeccanica-Confapi art. 29: "alle condizioni già previste
            per l'utilizzo dei permessi annui retribuiti di cui all'art. 22"),
            or :attr:`LeaveBucket.BANCA_ORE`, their own.
        year_end: The clause that pays the hours left with the December pay
            of their year (Autoscuole art. 16 c. 14: "dovranno essere
            retribuite alla fine di ogni anno"), required by an own account.
        in_tfr: Whether the hours paid enter the TFR base, as the overtime
            of the CCNL does; ``None`` follows the policy of the pay item.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bucket: LeaveBucket
    year_end: RuleProvenance | None = None
    in_tfr: bool | None = None

    @model_validator(mode="after")
    def _own_account_has_a_deadline(self) -> Self:
        if (self.bucket is LeaveBucket.BANCA_ORE) != (self.year_end is not None):
            msg = "year_end goes with the banca_ore bucket, and with it alone"
            raise ValueError(msg)
        return self

    @property
    def deadline(self) -> PermitDeadline | None:
        """December of the year of the hours; ``None`` without an own account."""
        if self.year_end is None:
            return None
        return PermitDeadline(
            carry_until_month=_DECEMBER,
            carry_years=0,
            carry_fixed=True,
            permits_hourly=True,
            buckets=(self.bucket,),
            provenance=self.year_end,
        )
