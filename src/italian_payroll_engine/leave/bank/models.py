"""Where the banked overtime hours are kept, and when those left are paid."""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.leave.deadline.models import PermitDeadline
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001
from italian_payroll_engine.working_time.types import OvertimeKind  # noqa: TC001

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
        year_end: The automatic payout clause, normally for the December pay
            of their year (Autoscuole art. 16 c. 14: "dovranno essere
            retribuite alla fine di ogni anno"). Also the source for rolling payout.
        payout_after_months: When set, pay each accrual month after this many
            months, instead of paying on a common calendar deadline.
        individual_deadline: The text gives each lot its own clock instead of
            a common calendar-year deadline. Track the hours, but do not
            invent a fixed yearly payout before that clock is implemented.
        individual_deadline_provenance: Signed clause for that clock.
        pay_month: Month whose pay settles the hours left, December by
            default (Logistica art. 13, Banca ore c. 9: "liquidate con le
            competenze del mese di maggio").
        carry_years: Years after that of the hours the month is of.
        year_end_pay: Whether the hours carried are paid at the pay of 31
            December of their year (same clause: "sulla base della
            retribuzione al 31 dicembre dell'anno di maturazione").
        in_tfr: Whether the hours paid enter the TFR base, as the overtime
            of the CCNL does; ``None`` follows the policy of the pay item.
        tier_bonus: When present, credit each hour at its paid overtime tier
            times (1 + tier_bonus), instead of the flat kind credit.
        service_conditional_payout: At the bank's deadline, pay only hours the
            caller states could not be rested for service reasons; the rest
            remain available, rather than automatically paying the balance.
        hours_credited: Hours one banked hour adds to the account, by kind of
            overtime, for a CCNL that turns the premium into rest too (Pulizia
            artigianato art. 28: "la traduzione in termini di quantità oraria
            delle maggiorazioni", with "un'ulteriore quantità [...] pari al
            5%": 1.3125 hours at 25%); a kind left out adds the hour alone.
        overtime_hour: Whether the hours left are paid at the hour of the
            overtime, with the rateo of the extra months it holds (Poste art.
            32: "maggiorazione del 15% della retribuzione oraria ordinaria
            calcolata secondo i criteri di cui all'art. 74"), and a stated
            ``OvertimeEvent.multiplier`` is then the one they are paid at.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bucket: LeaveBucket
    year_end: RuleProvenance | None = None
    individual_deadline: bool = False
    individual_deadline_provenance: RuleProvenance | None = None
    pay_month: int = Field(default=_DECEMBER, ge=1, le=_DECEMBER)
    carry_years: int = Field(default=0, ge=0, le=1)
    payout_after_months: int | None = Field(default=None, gt=0)
    year_end_pay: bool = False
    in_tfr: bool | None = None
    in_tfr_provenance: RuleProvenance | None = None
    tier_bonus: Annotated[Decimal, Field(ge=0)] | None = None
    hours_credited: dict[OvertimeKind, Annotated[Decimal, Field(ge=1)]] = Field(
        default_factory=dict
    )
    kind_premiums: dict[OvertimeKind, Annotated[Decimal, Field(ge=0)]] = Field(
        default_factory=dict
    )
    unused_extra: Decimal = Field(default=Decimal(0), ge=0)
    cashout_overtime: bool = False
    overtime_hour: bool = False
    service_conditional_payout: bool = False
    cashout_role: str | None = None
    max_hours_per_year: Decimal | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def _own_account_has_a_deadline(self) -> Self:
        if (self.bucket is LeaveBucket.BANCA_ORE) != (
            self.year_end is not None or self.individual_deadline
        ):
            msg = "year_end goes with the banca_ore bucket, and with it alone"
            raise ValueError(msg)
        if self.individual_deadline and self.year_end is not None:
            msg = "an individual deadline has no fixed year-end payout"
            raise ValueError(msg)
        if self.service_conditional_payout and self.year_end is None:
            msg = "conditional bank payout needs a calendar deadline"
            raise ValueError(msg)
        if self.payout_after_months is not None and (
            self.year_end is None
            or self.service_conditional_payout
            or self.year_end_pay
        ):
            msg = "rolling bank payout needs an unconditional current-pay clause"
            raise ValueError(msg)
        if self.year_end_pay and not self.carry_years:
            msg = "year_end_pay is of hours carried into the next year"
            raise ValueError(msg)
        return self

    @property
    def deadline(self) -> PermitDeadline | None:
        """The settlement terms; rolling banks ignore the calendar deadline."""
        if self.year_end is None:
            return None
        return PermitDeadline(
            carry_until_month=self.pay_month,
            carry_years=self.carry_years,
            carry_fixed=True,
            permits_hourly=True,
            buckets=(self.bucket,),
            provenance=self.year_end,
        )
