"""The pay a CCNL adds to a part time: the hours of rest paid, the weekend."""

from __future__ import annotations

from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.models import OvertimeBand
from italian_payroll_engine.working_time.supplement.models import SupplementBand

__all__ = ["PartTimePay", "PermitIndemnity", "WeekendPartTime"]


class PermitIndemnity(BaseModel):
    """The yearly allowance paid in place of a bucket of permits.

    Chimica art. 3 D 20: "un'indennità annua in cifra fissa (I.P.T.) da erogarsi in
    dodici quote mensili [...]: hs x ROL x Rh / 40", the pay of the hours of ROL of
    the full time in proportion to the weekly hours.

    Attributes:
        code: Code of the monthly quota.
        description: What it pays.
        bucket: The permits it stands for, which do not accrue.
        rest_role: Role (``Employment.roles``) of a worker who agreed in writing to
            take the hours instead.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    bucket: LeaveBucket
    rest_role: str
    provenance: RuleProvenance


class WeekendPartTime(BaseModel):
    """The premium of a part time of the Saturday and the Sunday.

    Chimica art. 3 D 17: 35% on the ordinary pay, 30% more on the hours past 20.

    Attributes:
        code: Code of the monthly premium.
        description: What it pays.
        role: Role (``Employment.roles``) of the worker.
        rate: Share of the monthly pay.
        long_week_hours: Hours a week past which ``long_week_rate`` is added.
        long_week_rate: Share added on the pay of those hours.
        base_allowances: Allowances the rate counts besides the minimo, the
            seniority and the individual elements.
        overtime_bands: Bands of the extra hours, in place of those of their kinds.
        supplement_bands: Bands of the ordinary hours, in place of those of the
            same work, the bands ``added`` to it excepted.
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    role: str
    rate: Decimal = Field(gt=0, le=1)
    long_week_hours: Decimal = Field(gt=0)
    long_week_rate: Decimal = Field(gt=0, le=1)
    base_allowances: tuple[str, ...] = ()
    overtime_bands: tuple[OvertimeBand, ...] = ()
    supplement_bands: tuple[SupplementBand, ...] = ()
    provenance: RuleProvenance


class PartTimePay(BaseModel):
    """The clauses of a CCNL on the pay of the part-time workers.

    Attributes:
        permit_indemnity: The allowance in place of the permits, if any.
        weekend: The premium of the weekend contracts, if any.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    permit_indemnity: PermitIndemnity | None = None
    weekend: WeekendPartTime | None = None
