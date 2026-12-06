"""The permit buckets of a CCNL: ROL and ex festività hours, and the new-hire ramp."""

from __future__ import annotations

from datetime import date  # noqa: TC003
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.leave.permit.supplements import PermitExtraHours
from ccnl_engine.leave.types import LeaveBucket, MonthCredit
from ccnl_engine.provenance.source.rule.models import RuleProvenance  # noqa: TC001

__all__ = ["NewHireRamp", "PermitExtraHours", "PermitHours", "PermitRules", "RampStep"]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class PermitHours(BaseModel):
    """Hours of a permit bucket a year, for the employers above a size.

    Attributes:
        hours: Hours a year of a full-time worker.
        headcount_above: The hours apply to an employer with more than this
            many employees; ``None`` for the hours of any employer.
        subsectors: The hours apply to an employer of these sub-sectors
            (``EmployerProfile.subsector``; Turismo art. 111 c. 2: 108 hours
            for the stabilimenti balneari, 104 for the others); empty for
            every other employer.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hours: Decimal = Field(gt=_ZERO)
    headcount_above: int | None = Field(default=None, ge=1)
    subsectors: tuple[str, ...] = ()


class RampStep(BaseModel):
    """Share of the hours a new hire accrues from a seniority on.

    Attributes:
        service_months_min: Months since the hire from which the share
            applies.
        share: Share of the yearly hours accrued, from 0 to 1.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    service_months_min: int = Field(ge=0)
    share: Decimal = Field(ge=_ZERO, le=_ONE)


def _check_steps(steps: tuple[RampStep, ...]) -> None:
    """Check the steps of a ramp start at 0 months and run in order.

    Raises:
        ValueError: When they do not.
    """
    months = [s.service_months_min for s in steps]
    if months[0] != 0 or months != sorted(set(months)):
        msg = f"ramp steps must start at 0 months, in order; got {months}"
        raise ValueError(msg)


class NewHireRamp(BaseModel):
    """Reduced hours of the workers hired after a date, by months of service.

    Attributes:
        hired_after: The ramp applies to the workers hired after this day.
        hired_until: The ramp applies to the workers hired up to this day
            included (Studi Art. 91 c.3: the hires within the term of the
            contract); ``None`` for every later hire.
        headcount_max: The ramp applies to an employer with at most this
            many employees (Farmacie Art. 24: "fino a 40 dipendenti");
            ``None`` for any employer.
        excluded_subsectors: Employer sub-sectors the ramp does not reach
            (Distribuzione cooperativa art. 147 (2024): the small imprese
            minori grant their hours "per tutti i lavoratori dipendenti").
        steps: Shares by months since the hire; the first starts at 0.
        seasonal_terms_excluded: The ramp does not reach a seasonal or peak
            fixed-term contract (Pubblici esercizi art. 114 c. 5).
        sector_seniority: The ramp counts the recognised seniority when
            longer than the months since the hire (art. 114 c. 6).
        provenance: Source of the ramp.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hired_after: date
    hired_until: date | None = None
    headcount_max: int | None = Field(default=None, ge=1)
    excluded_subsectors: tuple[str, ...] = ()
    steps: tuple[RampStep, ...] = Field(min_length=1)
    seasonal_terms_excluded: bool = False
    sector_seniority: bool = False
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        _check_steps(self.steps)
        return self

    def covers(self, headcount: int, subsector: str | None = None) -> bool:
        """Return whether the ramp applies to an employer of ``headcount``.

        Returns:
            ``False`` above :attr:`headcount_max` or for a ``subsector`` of
            :attr:`excluded_subsectors`.
        """
        if subsector is not None and subsector in self.excluded_subsectors:
            return False
        return self.headcount_max is None or headcount <= self.headcount_max

    def share(self, hired_on: date, service_months: int) -> Decimal:
        """Return the share of the hours a worker hired on ``hired_on`` accrues.

        Returns:
            1 for a worker hired on or before :attr:`hired_after` or after
            :attr:`hired_until`, else the share of the last step
            ``service_months`` reached.
        """
        until = self.hired_until
        if hired_on <= self.hired_after or (until is not None and hired_on > until):
            return _ONE
        reached = [s for s in self.steps if s.service_months_min <= service_months]
        return reached[-1].share


class WeekAbsorption(BaseModel):
    """Permit hours a shorter full-time week absorbs.

    Terziario Art. 133: "b) 39 ore settimanali. Si realizza attraverso
    l'assorbimento di 36 ore di permesso retribuito".

    Attributes:
        weekly_hours: Full-time week of the employment.
        hours: Yearly hours of the bucket the week absorbs.
        subsectors: Sub-sectors of the employer (``EmployerProfile.subsector``)
            whose week absorbs these hours instead of those of the entries
            without one (Commercio Art. 134: the supermercati on a 38-hour
            average); empty for every employer.
        provenance: Source of the absorption.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    weekly_hours: Decimal = Field(gt=_ZERO)
    hours: Decimal = Field(ge=_ZERO)
    subsectors: tuple[str, ...] = ()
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
        day_hours: Hours that make one day when the text pays the hours left
            by the day (Studi Art. 98: the retribuzione normale giornaliera
            of each of the four festività of 8 hours): at the end of the
            employment every ``day_hours`` hours are paid at the daily quota,
            the monthly pay over the ferie divisor; ``None`` when they are
            paid by the hour.
        week_absorption: Hours a shorter full-time week absorbs, by week.
        extra_hours: Dated, sector- or worker-shift-specific hours added to
            the base entitlement, never replacing it.
        provenance: Source of the hours.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bucket: LeaveBucket
    annual_hours: tuple[PermitHours, ...] = Field(min_length=1)
    includes_ex_festivita: bool = False
    month_credit: MonthCredit | None = None
    ramp: NewHireRamp | None = None
    entry_ramp: tuple[RampStep, ...] = ()
    day_hours: Decimal | None = Field(default=None, gt=_ZERO)
    week_absorption: tuple[WeekAbsorption, ...] = ()
    extra_hours: tuple[PermitExtraHours, ...] = ()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.bucket is LeaveBucket.FERIE:
            msg = "ferie are not a permit bucket: state them in LeaveRules"
            raise ValueError(msg)
        if self.includes_ex_festivita and self.bucket is not LeaveBucket.ROL:
            msg = "only the rol bucket can include the ex festività hours"
            raise ValueError(msg)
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
        if self.entry_ramp:
            _check_steps(self.entry_ramp)
        if () not in {h.subsectors for h in self.annual_hours}:
            msg = "annual_hours needs the tiers of the employers of no sub-sector"
            raise ValueError(msg)
        return self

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
            the tier without a size, less those the full-time ``week``
            absorbs (the entries of the ``subsector`` when it has some),
            never below zero.
        """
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
