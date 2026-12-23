"""Paid leave rules of a CCNL: ferie, ROL and ex festività, and their payout.

The ferie days of a year (:class:`LeaveRules`) are read by every CCNL file.
A CCNL whose text was read for the accrual also states how the days accrue
month by month (:class:`FerieAccrual`), the hours of each permit bucket
(:class:`PermitRules`) and the basis of the indemnity for the leave left
at the end of the employment (:class:`LeaveTermination`); a CCNL without
them accrues nothing and pays no residual leave (fail closed).
"""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.employment.rota.inputs import Rota  # noqa: TC001
from ccnl_engine.leave.bank.models import OvertimeBank  # noqa: TC001
from ccnl_engine.leave.deadline.models import PermitDeadline  # noqa: TC001
from ccnl_engine.leave.flexibility.models import FlexibilityPermits  # noqa: TC001
from ccnl_engine.leave.permit.models import PermitRules  # noqa: TC001
from ccnl_engine.leave.types import LeaveBucket, MonthCredit
from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = [
    "FerieAccrual",
    "LeaveEntitlementTier",
    "LeaveRules",
    "LeaveTermination",
    "RotaLeave",
    "WeekDaysLeave",
    "WeekDaysPermit",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class LeaveEntitlementTier(BaseModel):
    """One seniority-gated leave entitlement tier.

    When ``service_months_min`` months of service have elapsed, the worker
    is entitled to ``annual_days`` paid leave days per year. Tiers are
    evaluated in descending order of ``service_months_min``; the first
    matching tier wins. Use :class:`LeaveRules.default_annual_days` as
    the fallback when no tier matches or seniority is unknown.
    ``valid_from`` and ``valid_until`` (exclusive) bound the dates a tier is
    in force (Funzioni Centrali: the 26 days of the first three years end
    on 31 December 2026); ``None`` leaves that side open.
    A ``role`` keeps a tier for its holders, before the others (Metalmeccanica,
    first-level annex art. 7: "30 giorni lavorativi fino a 16 anni compiuti").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months_min: int = Field(default=0, ge=0)
    annual_days: Decimal = Field(gt=Decimal(0))
    valid_from: date | None = None
    valid_until: date | None = None
    role: str | None = None

    def in_force(self, day: date) -> bool:
        """Return whether the tier applies on ``day``.

        Returns:
            ``True`` from ``valid_from`` up to ``valid_until`` (exclusive).
        """
        after = self.valid_from is None or self.valid_from <= day
        return after and (self.valid_until is None or day < self.valid_until)


class FerieAccrual(BaseModel):
    """How the ferie days of the year accrue month by month.

    Attributes:
        month_credit: Which months accrue a twelfth of the days; ``None``
            when the text does not say how a month fraction counts: a month
            served in part accrues nothing and the accrual is not exact.
        settlement_step: Days the ferie accrued round up to when the
            employment ends: half a day in Logistica (art. 24 c. 3), a
            hundredth in Autoscuole (art. 22 c. 5: "al secondo decimale
            superiore nel caso di pagamento per cessazione di rapporto");
            ``None`` does not round them.
        provenance: Source of the twelfths and of the month rule.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month_credit: MonthCredit | None = None
    settlement_step: Decimal | None = Field(default=None, gt=_ZERO)
    provenance: RuleProvenance | None = None


class LeaveTermination(BaseModel):
    """Basis of the indemnity for the leave left at the end of the employment.

    Attributes:
        ferie_divisor: Divisor of the monthly pay that gives the indemnity
            of one day of ferie (Commercio Art. 159: twenty-six); ``None``
            when the text read gives none: the ferie left are not paid.
        permits_hourly: Whether the hours of the permit buckets left are
            paid at the hourly quota of the monthly pay (the monthly pay
            over the hourly divisor of the CCNL).  ``False`` when the text
            read gives no basis for them: they are not paid.
        ferie_in_tfr: Whether the indemnity of the ferie enters the TFR base
            by the CCNL (Commercio art. 253 leaves out the "indennità
            sostitutiva di ferie", not that of the permits); ``None``
            follows the policy of the pay item.
        provenance: Source of the basis.
        excess_recovery: The clause that lets the employer withhold the ferie
            taken beyond the accrual at the end (Autoscuole art. 22 c. 7:
            "avrà diritto di trattenere"); ``None`` when the text has none.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    ferie_divisor: Decimal | None = Field(default=None, gt=_ZERO)
    permits_hourly: bool
    ferie_in_tfr: bool | None = None
    provenance: RuleProvenance | None = None
    excess_recovery: RuleProvenance | None = None


class WeekDaysPermit(BaseModel):
    """The yearly hours of a permit bucket for a full-time week of some days.

    Studi professionali art. 91 c. 2: 40 hours "su 5 (cinque) giorni", 66
    "su 6 (sei) giorni".
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bucket: LeaveBucket
    hours: Decimal = Field(gt=_ZERO)
    provenance: RuleProvenance


class WeekDaysLeave(BaseModel):
    """The ferie days of a year for a full-time week of ``days`` working days.

    Studi professionali art. 99: 26 days "se l'orario è distribuito su 6
    (sei) giorni", 22 in the "settimana corta".  ``ferie_divisor``, when
    set, replaces the divisor of the indemnity for the ferie left at the
    end of the employment (Pulizia artigianato art. 34: the daily pay is
    the monthly pay over 22 or 26).  ``permit_hours`` replace the yearly
    hours of their bucket, of any employer size.  ``entitlement_tiers``
    replace the seniority tiers of the CCNL for that week (Elettrico art. 31:
    20 days up to 3 years then one more a year up to 24, 24 to 26 on six).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    days: int = Field(ge=5, le=6)
    annual_days: Decimal = Field(gt=_ZERO)
    entitlement_tiers: tuple[LeaveEntitlementTier, ...] = ()
    ferie_divisor: Decimal | None = Field(default=None, gt=_ZERO)
    permit_hours: tuple[WeekDaysPermit, ...] = ()
    provenance: RuleProvenance


class RotaLeave(BaseModel):
    """Ferie days of a year of a security guard on a rota.

    FEDERDAT art. 89: "25 giorni di lavoro quando si applica il sistema 5 + 1
    [...] 23 giorni [...] 6 + 1 + 1 [...] 22 giorni [...] 5 + 2".

    Attributes:
        rota: The rota (``Employment.rota``).
        annual_days: Ferie days of a year on it.
        provenance: Source of the days.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    rota: Rota
    annual_days: Decimal = Field(gt=_ZERO)
    provenance: RuleProvenance


class LeaveRules(BaseModel):
    """Layer 3 rules for paid leave (ferie and permessi).

    ``default_annual_days`` is the contractual entitlement when no
    seniority-gated tier matches or when seniority is unknown.
    ``entitlement_tiers`` (optional) list tiers in any order; the engine
    selects the one with the highest ``service_months_min`` that the
    worker has satisfied.  ``week_days_annual_days`` replace
    ``default_annual_days`` for the working days of the full-time week
    (``Employment.full_time_week_days``), and their tiers the CCNL's.
    ``ferie_accrual``, ``permits`` and
    ``termination`` are stated for a CCNL whose accrual was read; a CCNL
    without them accrues no leave.  ``permit_deadline`` pays the permits
    of a year not taken by its deadline.  ``rota_annual_days`` replace
    ``default_annual_days`` for the rota of a guard (``Employment.rota``).
    ``flexibility`` sets the permits a flexible week earns.
    ``banked_overtime`` is the account of the banked overtime hours
    (``OvertimeEvent.banked``); ``None`` keeps them out of the leave.

    ``provenance`` links this rule to its CCNL article.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    default_annual_days: Decimal = Field(gt=Decimal(0))
    entitlement_tiers: tuple[LeaveEntitlementTier, ...] = Field(default=())
    week_days_annual_days: tuple[WeekDaysLeave, ...] = ()
    provenance: RuleProvenance | None = None
    ferie_accrual: FerieAccrual | None = None
    permits: tuple[PermitRules, ...] = ()
    termination: LeaveTermination | None = None
    permit_deadline: PermitDeadline | None = None
    rota_annual_days: tuple[RotaLeave, ...] = ()
    flexibility: FlexibilityPermits | None = None
    banked_overtime: OvertimeBank | None = None

    @model_validator(mode="after")
    def _distinct_buckets(self) -> Self:
        buckets = [p.bucket for p in self.permits]
        pooled = any(p.includes_ex_festivita for p in self.permits)
        if len(set(buckets)) != len(buckets) or (
            pooled and LeaveBucket.EX_FESTIVITA in buckets
        ):
            msg = (
                "permits need distinct buckets, and no ex_festivita bucket "
                f"beside a rol pool that includes it; got {buckets}"
            )
            raise ValueError(msg)
        deadline = self.permit_deadline
        if deadline is not None and not set(deadline.buckets) <= set(buckets):
            msg = f"permit_deadline names buckets without permits: {deadline.buckets}"
            raise ValueError(msg)
        bank = self.banked_overtime
        if bank is not None and bank.year_end is None and bank.bucket not in buckets:
            msg = f"banked_overtime has no permits: {bank.bucket}"
            raise ValueError(msg)
        if self.rota_annual_days and self.entitlement_tiers:
            msg = "rota_annual_days exclude seniority entitlement_tiers"
            raise ValueError(msg)
        return self

    @property
    def buckets(self) -> frozenset[LeaveBucket]:
        """Buckets the CCNL accrues: ferie, permits, flexibility, overtime bank."""
        ferie = {LeaveBucket.FERIE} if self.ferie_accrual is not None else set()
        flex = {LeaveBucket.FLESSIBILITA} if self.flexibility is not None else set()
        bank = set() if self.banked_overtime is None else {self.banked_overtime.bucket}
        return frozenset(ferie | flex | bank | {p.bucket for p in self.permits})

    def annual_days(
        self,
        service_months: int | None,
        day: date,
        roles: frozenset[str] | None = None,
    ) -> Decimal:
        """Return the leave days of a year for a worker on ``day``.

        Returns:
            The days of the tier of a role among ``roles``, else those of
            the tier in force on ``day`` with the highest
            ``service_months_min`` the worker reached, else
            ``default_annual_days``.
        """
        current = [t for t in self.entitlement_tiers if t.in_force(day)]
        held = [t.annual_days for t in current if roles and t.role in roles]
        if held:
            return max(held)
        if service_months is None:
            return self.default_annual_days
        general = [t for t in current if t.role is None]
        tiers = [t for t in general if t.service_months_min <= service_months]
        if not tiers:
            return self.default_annual_days
        return max(tiers, key=lambda t: t.service_months_min).annual_days

    def days_depend_on_seniority(self, day: date) -> bool:
        """Return whether the days of a year on ``day`` depend on the seniority.

        Returns:
            ``True`` when two tiers in force, or a tier and the default,
            grant different days.
        """
        tiers = [t for t in self.entitlement_tiers if t.role is None]
        days = {t.annual_days for t in tiers if t.in_force(day)}
        return len(days | {self.default_annual_days}) > 1

    def settlement_in_tfr(self, bucket: LeaveBucket, *, policy: bool) -> bool:
        """Return whether the indemnity for what is left of ``bucket`` is in the TFR.

        Returns:
            The rule of :attr:`termination` for the ferie, of
            :attr:`banked_overtime` for its bucket, when the CCNL states one,
            else ``policy``, the treatment of the pay item.
        """
        rule = None
        if bucket is LeaveBucket.FERIE and self.termination is not None:
            rule = self.termination.ferie_in_tfr
        bank = self.banked_overtime
        if bank is not None and bucket is bank.bucket:
            rule = bank.in_tfr
        return policy if rule is None else rule
