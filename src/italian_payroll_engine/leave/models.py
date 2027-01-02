"""Paid leave rules of a CCNL: ferie, ROL and ex festività, and their payout.

The ferie days of a year (:class:`LeaveRules`) are read by every CCNL file.
A CCNL read for the accrual also states how the days accrue by month
(:class:`.FerieAccrual`), the hours of each permit bucket (:class:`PermitRules`)
and the basis of the indemnity at the end
(:class:`~italian_payroll_engine.leave.settlement.basis.models.LeaveTermination`).
"""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.rota.inputs import Rota  # noqa: TC001
from italian_payroll_engine.leave.accrual.ferie.models import FerieAccrual  # noqa: TC001
from italian_payroll_engine.leave.bank.models import OvertimeBank  # noqa: TC001
from italian_payroll_engine.leave.deadline.models import PermitDeadline  # noqa: TC001
from italian_payroll_engine.leave.flexibility.models import FlexibilityPermits  # noqa: TC001
from italian_payroll_engine.leave.hours.models import PeriodHours  # noqa: TC001
from italian_payroll_engine.leave.permit.models import PermitRules  # noqa: TC001
from italian_payroll_engine.leave.prior_year.models import (
    PriorYearFerieAllowance,  # noqa: TC001
)
from italian_payroll_engine.leave.reduction.models import BankedReduction  # noqa: TC001
from italian_payroll_engine.leave.settlement.basis.models import LeaveTermination  # noqa: TC001
from italian_payroll_engine.leave.types import LeaveBucket
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = [
    "LeaveEntitlementTier",
    "LeaveRules",
    "RotaLeave",
    "WeekDaysLeave",
    "WeekDaysPermit",
]

_ZERO = Decimal(0)


class LeaveEntitlementTier(BaseModel):
    """One seniority-gated leave entitlement tier.

    When ``service_months_min`` months of service have elapsed, the worker
    is entitled to ``annual_days`` paid leave days per year; the highest tier
    reached wins, else :attr:`LeaveRules.default_annual_days`.
    ``valid_from`` and ``valid_until`` (exclusive) bound the dates a tier is
    in force (Funzioni Centrali: the 26 days of the first three years end
    on 31 December 2026); ``None`` leaves that side open.
    A ``role`` keeps a tier for its holders, before the others (Metalmeccanica,
    first-level annex art. 7: "30 giorni lavorativi fino a 16 anni compiuti").
    ``priority`` lets a more specific held role override a general held role.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months_min: int = Field(default=0, ge=0)
    annual_days: Decimal = Field(gt=Decimal(0))
    valid_from: date | None = None
    valid_until: date | None = None
    role: str | None = None
    priority: int = Field(default=0, ge=0)

    def in_force(self, day: date) -> bool:
        """Return whether the tier applies on ``day``.

        Returns:
            ``True`` from ``valid_from`` up to ``valid_until`` (exclusive).
        """
        after = self.valid_from is None or self.valid_from <= day
        return after and (self.valid_until is None or day < self.valid_until)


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

    days: int = Field(ge=4, le=6)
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


class HireYearLeave(BaseModel):
    """Calendar-year exception to the usual annual entitlement.

    ``annual_days`` is the rate before prorating by served months. A cap
    applies to the resulting hire-year days, and a role restricts the rate
    and cap to hires in the specified classification.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    annual_days: Decimal = Field(gt=_ZERO)
    cap_days: Decimal | None = Field(default=None, gt=_ZERO)
    role: str | None = None


class LeaveRules(BaseModel):
    """Layer 3 rules for paid leave (ferie and permessi).

    ``default_annual_days`` is the entitlement when no seniority tier matches or
    the seniority is unknown.  ``entitlement_tiers`` list tiers in any order: the
    one with the highest ``service_months_min`` the worker has satisfied counts.
    ``week_days_annual_days`` replace ``default_annual_days`` for the working
    days of the full-time week (``Employment.full_time_week_days``), and their
    tiers the CCNL's.  ``ferie_accrual``, ``permits`` and ``termination`` are
    stated for a CCNL whose accrual was read; one without them accrues no leave.
    ``permit_deadline`` pays the permits of a year not taken by its deadline.
    ``rota_annual_days`` replace ``default_annual_days`` for the rota of a guard
    (``Employment.rota``).  ``flexibility`` sets the permits a flexible week
    earns.  ``banked_overtime`` is the account of the hours of
    ``OvertimeEvent.banked``.  ``period_hours`` pays the days at the hours of
    the months they matured in. ``vertical_week_prorated`` scales ferie days
    by worked weekdays of a stated pattern, never by horizontal hours.
    ``vertical_week_provenance`` identifies the source of this proration.
    ``ferie_week_days`` is the contractual week used to place the stated
    days of a leave event on either side of an hours change.
    ``first_year_disabled_minimum`` holds the first- and second-semester
    minimum for a worker with the ``disabled_law_68`` role. With a capped
    ``hire_year``, the disabled entitlement replaces the ordinary hire-year
    rate. An uncapped rule instead counts the first fraction as a full month.
    ``prior_year_allowance`` adds to each day of ferie taken a share of the
    variable pay of the year before.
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
    banked_reduction: BankedReduction | None = None
    period_hours: PeriodHours | None = None
    vertical_week_prorated: bool = False
    vertical_week_provenance: RuleProvenance | None = None
    ferie_week_days: int | None = Field(default=None, ge=5, le=6)
    donated_ferie_annual_cap: int | None = Field(default=None, gt=0)
    first_year_disabled_minimum: tuple[Decimal, Decimal] | None = None
    hire_year: HireYearLeave | None = None
    prior_year_allowance: PriorYearFerieAllowance | None = None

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
        if deadline is not None and not deadline.every_bucket <= set(buckets):
            msg = f"permit_deadline: no permits of {sorted(deadline.every_bucket)}"
            raise ValueError(msg)
        bank = self.banked_overtime
        if (
            bank is not None
            and bank.year_end is None
            and not bank.individual_deadline
            and bank.bucket not in buckets
        ):
            msg = f"banked_overtime has no permits: {bank.bucket}"
            raise ValueError(msg)
        accrual = self.ferie_accrual
        if self.period_hours and accrual is not None and accrual.first_month != 1:
            msg = "period_hours reads the calendar year, not another leave year"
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
        if self.banked_reduction is not None:
            bank.add(LeaveBucket.WORKING_TIME_REDUCTION)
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
        held = [
            t
            for t in current
            if roles
            and t.role in roles
            and t.service_months_min <= (service_months or 0)
        ]
        if held:
            latest = {
                t.role: t for t in sorted(held, key=lambda t: t.service_months_min)
            }
            top = max(t.priority for t in latest.values())
            return max(t.annual_days for t in latest.values() if t.priority == top)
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
            The CCNL rule, else ``policy``, the treatment of the pay item.
        """
        rule, end = None, self.termination
        if end is not None:
            permit = bucket is not LeaveBucket.FERIE
            rule = end.permits_in_tfr if permit else end.ferie_in_tfr
        bank = self.banked_overtime
        if bank is not None and bucket is bank.bucket:
            rule = bank.in_tfr
        return policy if rule is None else rule

    def for_roles(self, roles: frozenset[str] | None) -> LeaveRules:
        """Return the rules with the basis of the indemnity of ``roles``.

        Returns:
            Itself when no role held has a divisor of its own.
        """
        basis = None if self.termination is None else self.termination.of_roles(roles)
        if basis is self.termination:
            return self
        return self.model_copy(update={"termination": basis})
