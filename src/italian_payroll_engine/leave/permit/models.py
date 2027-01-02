"""The permit buckets of a CCNL: ROL and ex festività hours."""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.leave.accrual.abolished.rules import (
    DEFAULT_ABOLISHED_DAYS,
    AbolishedDay,
)
from italian_payroll_engine.leave.permit.absorption.models import WeekAbsorption
from italian_payroll_engine.leave.permit.ramp.models import (
    NewHireRamp,
    RampStep,
    check_steps,
)
from italian_payroll_engine.leave.permit.seniority.rules import SeniorityHours
from italian_payroll_engine.leave.permit.supplements.models import (
    PermitExtraHours,
    PermitRaise,
)
from italian_payroll_engine.leave.types import LeaveBucket, MonthCredit
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = [
    "PermitExtraHours",
    "PermitHours",
    "PermitRaise",
    "PermitRules",
    "SeniorityHours",
    "WeekAbsorption",
    "WorkedWeekHours",
]

_ZERO = Decimal(0)
#: A share of the yearly hours, from 0 to 1.
_Share = Annotated[Decimal, Field(ge=_ZERO, le=Decimal(1))]


class PermitHours(BaseModel):
    """Hours of a permit bucket a year, for the employers above a size.

    Attributes:
        hours: Hours a year of a full-time worker, days for a bucket
            counted in days (:attr:`~LeaveBucket.unit`); 0 for a bucket only
            some workers accrue, through its ``extra_hours`` (Cooperative
            sociali art. 54: the 26 hours of the night workers).
        headcount_above: The hours apply to an employer with more than this
            many employees; ``None`` for the hours of any employer.
        subsectors: The hours apply to an employer of these sub-sectors
            (``EmployerProfile.subsector``; Turismo art. 111 c. 2: 108 hours
            for the stabilimenti balneari, 104 for the others); empty for
            every other employer.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal = Field(ge=_ZERO)
    headcount_above: int | None = Field(default=None, ge=1)
    subsectors: tuple[str, ...] = ()


class WorkedWeekHours(BaseModel):
    """Extra permit hours per worked week for a stated assignment.

    Attributes:
        role: Employer-stated assignment required for the weekly credit.
        hours: Permit hours earned for each week with at least one worked day.
        prorate: Scale the weekly hours by the same part-time ratio as annual hours.
        provenance: Signed source of the weekly credit.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    role: str = Field(min_length=1)
    hours: Decimal = Field(gt=_ZERO)
    prorate: bool = False
    provenance: RuleProvenance | None = None


class PermitRules(BaseModel):
    """Yearly hours of a permit bucket and how they accrue.

    Attributes:
        bucket: The bucket: :attr:`~LeaveBucket.ROL` or
            :attr:`~LeaveBucket.EX_FESTIVITA`.
        annual_hours: Hours a year by employer size and sub-sector; among
            the tiers of the employer's sub-sector, else those naming none,
            the tier of the largest ``headcount_above`` the employer exceeds
            applies, else the tier without one.
        includes_ex_festivita: Whether the hours hold those of the abolished
            festivities (a single pool): the CCNL then has no separate
            :attr:`~LeaveBucket.EX_FESTIVITA` bucket.
        month_credit: Which months accrue a twelfth of the hours; ``None``
            when the text does not say how a month fraction counts.
        ramp: Reduced hours of the workers hired after a date.
        entry_ramp: Shares of the hours of a worker hired on the entry pay
            of the CCNL (``Permanent.entry_pay``), by months since the hire,
            in place of :attr:`ramp` (Studi Art. 91 c.4: the contratto di
            reimpiego of art. 56, 50% from the sixth month, 75% from the
            twelfth to the eighteenth, 100% after); empty when none.
        apprentice_shares: Shares of the hours of a professionalising
            apprentice in the first and in the second half of the
            apprenticeship, in place of :attr:`ramp` (Commercio art. 53: 50%
            from half the length, 100% from its end); ``None`` when none.
        first_level_hours: Hours a year of a first-level apprentice
            (D.Lgs. 81/2015 art. 43), whole and in place of every other figure
            (Metalmeccanica Federmeccanica, first-level annex art. 7: "40 ore
            a titolo di PAR"); ``None`` when the text names none.
        day_hours: Hours that make one day when the text pays the hours left
            by the day (Studi Art. 98: the retribuzione normale giornaliera
            of each of the four festività of 8 hours): at the end of the
            employment every ``day_hours`` hours are paid at the daily quota,
            the monthly pay over the ferie divisor; ``None`` when they are
            paid by the hour.
        week_absorption: Hours a shorter full-time week absorbs, by week.
        extra_hours: Dated, sector- or worker-shift-specific hours added to
            the base entitlement, never replacing it.
        seniority_hours: Hours added from a length of service, by tier (the
            highest reached applies).
        raises: Figures the base entitlement is raised to for the holders of
            a role (Turismo art. 114 c. 5: 116 hours), or exact role-specific
            figures when ``replaces_base`` is set (SMI art. 33).
        patron_day: Whether the yearly hours accrue whole on the patron
            saint day of an employer that replaced that holiday with them
            (Logistica art. 60 c. 7: "matureranno al momento della
            festività"), instead of a twelfth a month; the hours of any
            other employer accrue nothing.
        abolished_festivities: Whether the yearly hours accrue in equal shares
            on qualifying abolished holidays instead of monthly twelfths.
        abolished_days: The agreement's abolished-holiday calendar; defaults
            to the four dates used by Terme art. 32.
        abolished_scheduled_only: Credit an abolished holiday only when the
            worker's ordinary weekly schedule includes its weekday.
        abolished_reduction_weeks: Full-time weeks for which permanent area
            staff also give up the first qualifying day during the same period.
        abolished_quadro_reduction_through: Last year in which a quadro loses
            the first eligible abolished-holiday day (ABI art. 61 c. 5).
        absences_by_day: Whether an absence without pay takes off its share
            of the working days of the month, the month rule holding for the
            hires and the exits alone (Terme art. 18 4) III: "I riposi di cui
            sopra non matureranno per i periodi di assenza [...] senza
            diritto a retribuzione"); ``False`` applies the month rule to
            the absences too.
        unpaid_days_unserved: Whether the days without any pay are not served
            toward these hours, whatever the caller states of the other
            institutes: the month rule counts the days left, or takes a
            twenty-sixth off for each under that rule (Turismo art.
            111 c. 9, FIPE art. 114 c. 14: "non maturano per i periodi di
            assenza del lavoratore senza diritto alla retribuzione"). A day
            worked in part is a day served.
        parental_leave_unserved: Whether the days of a parental leave are among the
            days absent of ``absences_by_day`` or of ``unpaid_days_unserved``,
            by the measure the bucket states (Logistica art. 9 c. 14:
            "riproporzionati su base annua in rapporto alle assenze non
            retribuite (assenze facoltative post-partum, aspettativa, ecc.)";
            art. 34 c. 5 D.Lgs. 151/2001 keeps them in "salvo quanto
            diversamente previsto dalla contrattazione collettiva").
        worked_days_only: Whether only the days of work mature the hours, with
            those the text counts as such: the days without pay, of a parental
            leave and of an ordinary sickness are not served (Gomma Plastica
            art. 9 c. 4: "in proporzione diretta con l'effettiva attività
            lavorativa prestata").
        minimum_taken_hours: Smallest permitted request from this hourly bucket.
        excluded_roles: Roles (``Employment.roles``) whose holders accrue
            none of the hours (Chimica art. 13 A: the reductions go to the
            "lavoratori giornalieri e turnisti non a ciclo continuo").
        worked_week_hours: Additional hours per worked week for a role
            certified by the employer, independent of the annual credit.
        provenance: Source of the hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bucket: LeaveBucket
    annual_hours: tuple[PermitHours, ...] = Field(min_length=1)
    includes_ex_festivita: bool = False
    month_credit: MonthCredit | None = None
    ramp: NewHireRamp | None = None
    entry_ramp: tuple[RampStep, ...] = ()
    apprentice_shares: tuple[_Share, _Share] | None = None
    first_level_hours: Decimal | None = Field(default=None, gt=_ZERO)
    day_hours: Decimal | None = Field(default=None, gt=_ZERO)
    minimum_taken_hours: Decimal | None = Field(default=None, gt=_ZERO)
    week_absorption: tuple[WeekAbsorption, ...] = ()
    extra_hours: tuple[PermitExtraHours, ...] = ()
    seniority_hours: tuple[SeniorityHours, ...] = ()
    raises: tuple[PermitRaise, ...] = ()
    patron_day: bool = False
    abolished_festivities: bool = False
    abolished_days: tuple[AbolishedDay, ...] = Field(
        default=DEFAULT_ABOLISHED_DAYS, min_length=1
    )
    abolished_scheduled_only: bool = False
    abolished_quadro_reduction_through: int | None = Field(default=None, ge=1900)
    abolished_reduction_weeks: frozenset[Decimal] = frozenset()
    absences_by_day: bool = False
    unpaid_days_unserved: bool = False
    parental_leave_unserved: bool = False
    worked_days_only: bool = False
    excluded_roles: tuple[str, ...] = ()
    worked_week_hours: WorkedWeekHours | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        """Validate the bucket, absence measure, and yearly-hour tiers.

        Returns:
            This validated permit clause.

        Raises:
            ValueError: When a clause combines incompatible options or tiers.
        """
        self._check_bucket_options()
        self._check_absence_measure()
        self._check_hour_tiers()
        if self.entry_ramp:
            check_steps(self.entry_ramp)
        if () not in {h.subsectors for h in self.annual_hours}:
            msg = "annual_hours needs the tiers of the employers of no sub-sector"
            raise ValueError(msg)
        return self

    def _check_bucket_options(self) -> bool:
        """Validate the permit bucket and abolished-holiday options.

        Returns:
            True for compatible options.

        Raises:
            ValueError: For an invalid bucket or holiday configuration.
        """
        if self.bucket is LeaveBucket.FERIE:
            msg = "ferie are not a permit bucket: state them in LeaveRules"
            raise ValueError(msg)
        if self.includes_ex_festivita and self.bucket is not LeaveBucket.ROL:
            msg = "only the rol bucket can include the ex festività hours"
            raise ValueError(msg)
        if (
            self.abolished_scheduled_only or self.abolished_quadro_reduction_through
        ) and not self.abolished_festivities:
            msg = "abolished-holiday eligibility needs abolished_festivities"
            raise ValueError(msg)
        return True

    def _check_absence_measure(self) -> bool:
        """Validate that parental absences use exactly one stated measure.

        Returns:
            True for a compatible absence measure.

        Raises:
            ValueError: For conflicting or missing absence measures.
        """
        if self.absences_by_day + self.unpaid_days_unserved + self.worked_days_only > 1:
            msg = (
                "absences_by_day, unpaid_days_unserved and worked_days_only are "
                "different measures: state one"
            )
            raise ValueError(msg)
        measured = self.absences_by_day or self.unpaid_days_unserved
        if self.parental_leave_unserved and not measured:
            msg = "parental_leave_unserved needs a measure of the absences"
            raise ValueError(msg)
        return True

    def _check_hour_tiers(self) -> bool:
        """Validate unique yearly-hour tiers for every sub-sector group.

        Returns:
            True for valid tiers.

        Raises:
            ValueError: For duplicate sizes or a missing default tier.
        """
        for group in {h.subsectors for h in self.annual_hours}:
            sizes = [
                h.headcount_above for h in self.annual_hours if h.subsectors == group
            ]
            if sizes.count(None) != 1 or len(set(sizes)) != len(sizes):
                msg = (
                    "annual_hours needs, for each set of sub-sectors, one tier "
                    f"without headcount_above and distinct sizes; got {sizes}"
                )
                raise ValueError(msg)
        return True

    def hours_for(
        self,
        headcount: int,
        week: Decimal | None = None,
        subsector: str | None = None,
        *,
        day: date | None = None,
        qualifying_shifts: bool | None = None,
        weekly_shifts: int | None = None,
        roles: frozenset[str] | None = None,
        hired_on: date | None = None,
    ) -> Decimal:
        """Return the yearly hours of a full-time worker of an employer.

        Returns:
            Among the tiers of ``subsector`` (else those naming none), the
            hours of the largest size ``headcount`` exceeds, else those of
            the tier without a size, raised to the figure of a role held
            (:attr:`raises`), less those the full-time ``week``
            absorbs (the entries of the ``subsector`` when it has some),
            never below zero; none for a holder of :attr:`excluded_roles`.
        """
        if roles and roles.intersection(self.excluded_roles):
            return _ZERO
        tiers = [h for h in self.annual_hours if subsector in h.subsectors] or [
            h for h in self.annual_hours if not h.subsectors
        ]
        above = [
            h
            for h in tiers
            if h.headcount_above is not None and headcount > h.headcount_above
        ]
        if above:
            hours = max(above, key=lambda h: h.headcount_above or 0).hours
        else:
            hours = next(h.hours for h in tiers if h.headcount_above is None)
        matched = [r for r in self.raises if roles and r.role in roles]
        exact = [r.hours for r in matched if r.replaces_base]
        hours = max(exact) if exact else max([hours, *(r.hours for r in matched)])
        same_week = [a for a in self.week_absorption if a.weekly_hours == week]
        chosen = [a for a in same_week if subsector in a.subsectors] or [
            a for a in same_week if not a.subsectors
        ]
        absorbed = sum((a.hours for a in chosen), _ZERO)
        return max(hours - absorbed, _ZERO) + self._extra_for(
            day,
            subsector,
            qualifying_shifts,
            weekly_shifts,
            roles=roles,
            hired_on=hired_on,
        )

    def _extra_for(
        self,
        day: date | None,
        subsector: str | None,
        shifts: bool | None,
        weekly: int | None,
        *,
        roles: frozenset[str] | None = None,
        hired_on: date | None = None,
    ) -> Decimal:
        """Sum the applicable additive annual hours.

        Returns:
            Extra annual hours for a dated competence month.
        """
        return sum(
            (
                item.hours
                for item in self.extra_hours
                if day is not None
                and not item.paid_with_thirteenth
                and item.applies(
                    day, subsector, shifts, weekly, roles=roles, hired_on=hired_on
                )
            ),
            _ZERO,
        )
