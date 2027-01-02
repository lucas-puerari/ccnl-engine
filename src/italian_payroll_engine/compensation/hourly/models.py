"""Pay by the hour of a worker category and the percentages on its hours.

The CCNL edilizia pays the operai by the hour: the monthly elements over the
hourly divisor, for every hour of normal work actually worked (Allegato A),
and on the same hours the percentages of Art. 5 (riposi annui, paid with
the pay) and of Art. 18 (ferie and gratifica natalizia, accrued with the
Cassa Edile net of the withholdings, Allegato D).
"""

from __future__ import annotations

from collections.abc import Set as AbstractSet
from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.hardship.models import HardshipAllowances
from italian_payroll_engine.compensation.hourly.absence.models import AbsencePercentage
from italian_payroll_engine.compensation.hourly.absorption.models import ShiftAbsorption
from italian_payroll_engine.compensation.hourly.month.models import MonthHours
from italian_payroll_engine.compensation.hourly.rate.models import (
    HourlyRate,
    PrintedHour,
    RoleMinimum,
    SubsectorRise,
)
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "HourlyPay",
    "HourlyPercentage",
    "PercentageSettlement",
]

_ZERO = Decimal(0)
_ONE = Decimal(1)


class PercentageSettlement(StrEnum):
    """Who the percentage on the hours worked is paid to.

    Attributes:
        CASH: Paid to the worker with the pay of the period.
        CASSA_EDILE: A gross earning of the worker the employer accrues
            with the Cassa Edile: contributions and taxes are withheld on
            it, then ``net_rate`` of the base is withheld from the pay and
            remitted to the Cassa (CCNL edilizia, Allegato D).
    """

    CASH = "cash"
    CASSA_EDILE = "cassa_edile"


class HourlyPercentage(BaseModel):
    """A percentage of the hourly elements on the hours worked.

    Attributes:
        code: Code of the percentage, unique in the CCNL.
        description: Name of the percentage.
        rate: Share of the base it pays.
        base_allowances: Fixed allowances that join the base salary in its base.
        include_individual: Whether the individual elements (a superminimo) join.
        include_territorial: Whether the elements of a territorial agreement join
            the base (operai agricoli OTD, art. 50: the contratto provinciale).
        include_company: Whether the elements of a company agreement join
            the base: the salario integrativo of a contratto aziendale or
            consortile (Cooperative agricole OTD, art. 60: "Sul salario
            integrativo si applica il terzo elemento").
        excluded: Codes of stated elements that never join the base (Edilizia
            art. 12: the EVR "non avrà incidenza sui singoli istituti").
        whole_pay: Whether its base is the whole cash pay of the hours, the
            seniority and every cash allowance included (Studi art. 58: the
            ratei of the pay itself); the other base fields are then unused.
        settlement: Who it is paid to.
        net_rate: Share of the base withheld from the pay and accrued with
            the Cassa Edile; set for ``cassa_edile`` alone.
        tfr_relevant: Whether it enters the TFR base (operai agricoli OTD:
            'il TFR non si calcola sul terzo elemento').
        fixed_term_years: Consecutive qualifying years with the employer a
            fixed-term worker needs to be paid it
            (``FixedTerm.qualifying_years``; operai agricoli art. 54-bis);
            ``None`` pays it to every worker of the rule.
        role: Role code (``Employment.roles``) a worker must hold to be paid it
            (Edilizia Art. 21 B: armamento ferroviario); ``None`` for all.
        worked_hours_only: Whether it is paid on the hours worked, the overtime
            in and the holidays out (Art. 21 B: "di effettivo lavoro").
        absence: Its rates on the normal hours of the sick and injury
            days (:mod:`~italian_payroll_engine.compensation.hourly.absence.models`);
            ``None`` when it is paid on the hours worked alone.
        absorbed: Hours of it the shifts of a shorter week take off, if any.
        provenance: Source of the clause.

    Raises:
        ValueError: When a rate is outside [0, 1], or ``net_rate`` (or an absence
            band's) is set against the settlement or exceeds ``rate``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    rate: TimeSeries
    base_allowances: tuple[str, ...] = ()
    include_individual: bool = False
    include_territorial: bool = False
    include_company: bool = False
    excluded: tuple[str, ...] = ()
    whole_pay: bool = False
    settlement: PercentageSettlement
    net_rate: TimeSeries | None = None
    tfr_relevant: bool = True
    fixed_term_years: int | None = Field(default=None, ge=1)
    role: str | None = None
    worked_hours_only: bool = False
    absence: AbsencePercentage | None = None
    absorbed: ShiftAbsorption | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_rates(self) -> Self:
        accrued = self.settlement is PercentageSettlement.CASSA_EDILE
        bands = () if self.absence is None else self.absence.bands
        if any(accrued != (band.net_rate is not None) for band in bands) or (
            accrued != (self.net_rate is not None)
        ):
            msg = f"percentage {self.code}: net_rate is set for cassa_edile alone"
            raise ValueError(msg)
        for series in (self.rate, self.net_rate):
            for period in () if series is None else series.periods:
                if period.value is not None and not _ZERO <= period.value <= _ONE:
                    msg = f"percentage {self.code}: rates must be within [0, 1]"
                    raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _check_net_within_gross(self) -> Self:
        for period in () if self.net_rate is None else self.net_rate.periods:
            gross = self.rate.period_at(period.valid_from)
            if period.value is not None and (
                gross is None or gross.value is None or period.value > gross.value
            ):
                msg = f"percentage {self.code}: net_rate exceeds rate"
                raise ValueError(msg)
        return self


class HourlyPay(BaseModel):
    """Worker categories the CCNL pays by the hour.

    A run that posts the monthly pay of such a worker pays the pay chain
    (base salary, seniority and fixed allowances) as its monthly amounts
    over the hourly divisor, times ``PeriodFacts.ordinary_hours_worked``:
    the ferie, the permits and the other hours not worked are not paid as
    days of the month.

    Attributes:
        categories: Worker categories paid by the hour without a stated role.
        levels: Levels paid by the hour whatever the category (Portieri arts.
            122 and 124 c. 3: the profiles B, D2 and D4).
        month: How the hours of a month are counted when the run does not state
            them (:class:`~.month.models.MonthHours`); ``None`` asks for them.
        every_worker: Whether the pay is by the hour whatever the category:
            the CCNL of an intermittent worker
            (:mod:`~italian_payroll_engine.compensation.intermittent.rules`).
        rates: Hourly rates selected by caller-stated role and level. These
            take precedence over category-based monthly pay divided by hours.
        rates_price_supplements: Whether the hour of a selected rate is also that of
            the overtime, the nights and the holidays (Panificazione artigianato
            art. 21 quinquies: the 37% is on the "spettanze dovute per la
            prestazione di lavoro"); false keeps the hour of the level.
        role_minimum: Component minimum of a role priced from a reference level.
        subsector_rise: Rise of ``rates`` in some sub-sectors, if any.
        percentages: Percentages of the hourly elements on the same hours.
        holiday_hours: Hours paid per holiday the caller states, apart from
            those worked.  ``None`` when no rule is encoded.
        holiday_hours_by_level: Those of a level (Edilizia ANCE art. 17: 9.6).
        holiday_hours_by_week: Those of a full-time week that differs (Edilizia
            artigianato art. 20: ten hours on the 48 of the discontinui).
        weekly_hours_by_level: Normal week of the levels that differ, where the
            worker states none (the same art. 6: 48 hours; 9.6 a day of five).
        holiday_provenance: Source of the holiday treatment and those weeks.
        minimum_service_hours: Hours a service paid by a selected rate is
            paid at least, each service apart (Turismo art. 155 c. 3: "rapportato
            ad un servizio minimo di quattro ore"); ``None`` without a minimum.
        minimum_service_provenance: Source of the minimum.
        supplementary_factor: Weight of a supplementary hour of a part-time
            worker (``OvertimeKind.SUPPLEMENTARY``, by night too) in the bases of the
            percentages and of the TFR, its hour and premium (Edilizia ANCE
            Art. 78: 1.20, "che avrà incidenza su tutti gli istituti");
            ``None`` when its compensation enters neither.
        supplementary_provenance: Source of the incidence.
        hardship: Percentages of the hours worked in conditions of hardship
            the caller states (``HardshipWorkEvent``; Edilizia Art. 20);
            ``None`` without them.
        higher_duties: Clause that pays the hours worked on the duties of a
            higher level at the pay of that level (Edilizia ANCE Art. 3), as
            ``ContributableHours.at_levels`` states them; ``None`` when the
            data hold none.
        printed_hour: Elements whose hour the CCNL prints in cents, ``None``
            to pay the hours on the monthly amounts, rounded once.
        provenance: Source of the clause.

    Raises:
        ValueError: When two percentages share a code.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    categories: tuple[WorkerCategory, ...] = ()
    levels: tuple[str, ...] = ()
    month: MonthHours | None = None
    every_worker: bool = False
    rates: tuple[HourlyRate, ...] = ()
    rates_price_supplements: bool = False
    role_minimum: RoleMinimum | None = None
    subsector_rise: SubsectorRise | None = None
    percentages: tuple[HourlyPercentage, ...] = ()
    holiday_hours: Decimal | None = Field(default=None, gt=0)
    holiday_hours_by_level: dict[str, Decimal] = Field(default_factory=dict)
    holiday_hours_by_week: dict[Decimal, Decimal] = Field(default_factory=dict)
    weekly_hours_by_level: dict[str, Decimal] = Field(default_factory=dict)
    holiday_provenance: RuleProvenance | None = None
    minimum_service_hours: Decimal | None = Field(default=None, gt=0)
    minimum_service_provenance: RuleProvenance | None = None
    supplementary_factor: Decimal | None = Field(default=None, gt=1)
    supplementary_provenance: RuleProvenance | None = None
    hardship: HardshipAllowances | None = None
    higher_duties: RuleProvenance | None = None
    printed_hour: PrintedHour | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_codes(self) -> Self:
        if (self.holiday_hours is None) != (self.holiday_provenance is None):
            msg = "holiday hours require their own provenance"
            raise ValueError(msg)
        by_level, by_week = self.holiday_hours_by_level, self.holiday_hours_by_week
        own = (*by_level.values(), *by_week.values())
        if own and (self.holiday_hours is None or min(own) <= 0):
            msg = "holiday hours apart need positive hours and holiday_hours"
            raise ValueError(msg)
        if (self.minimum_service_hours is None) != (
            self.minimum_service_provenance is None
        ):
            msg = "a minimum per service requires its own provenance"
            raise ValueError(msg)
        if self.subsector_rise is not None and not self.rates:
            msg = "a sub-sector rise needs rates to raise"
            raise ValueError(msg)
        if self.rates_price_supplements and not self.rates:
            msg = "the supplements need rates to be priced on"
            raise ValueError(msg)
        if not (self.categories or self.levels or self.every_worker or self.rates):
            msg = "hourly_pay needs categories, levels, every_worker or rates"
            raise ValueError(msg)
        keys = [(r.role, r.level) for r in self.rates]
        if len(set(keys)) != len(keys):
            msg = f"hourly_pay rates repeat a role and level: {keys}"
            raise ValueError(msg)
        codes = [p.code for p in self.percentages]
        if len(set(codes)) != len(codes):
            msg = f"hourly_pay percentages repeat a code: {codes}"
            raise ValueError(msg)
        return self

    def pays_by_hour(self, category: WorkerCategory | None, level: str) -> bool:
        """Return whether a worker is paid by the hour without a selected rate.

        Returns:
            True for a category or a level of the clause, or for every worker.
        """
        return self.every_worker or category in self.categories or level in self.levels

    def check_names(
        self, levels: AbstractSet[str], allowances: AbstractSet[str]
    ) -> None:
        """Check that the CCNL has the levels and the allowances named here.

        Raises:
            ValueError: When one is not among ``levels`` or ``allowances``.
        """
        unknown = sorted(set(self.levels) - levels)
        if unknown:
            msg = f"hourly_pay names unknown levels {unknown}"
            raise ValueError(msg)
        named = [
            (f"percentage {p.code!r}", p.base_allowances) for p in self.percentages
        ]
        if self.printed_hour is not None:
            named.append(("printed_hour", self.printed_hour.allowances))
        for name, codes in named:
            unknown = sorted(set(codes) - allowances)
            if unknown:
                msg = f"hourly_pay {name} names unknown allowances {unknown}"
                raise ValueError(msg)

    def holiday_hours_of(
        self, level: str | None, week: Decimal | None = None
    ) -> Decimal | None:
        """Return the hours of a holiday for a level and a full-time week.

        Returns:
            The level's own hours, else those of the week, else ``holiday_hours``.
        """
        if level is not None and level in self.holiday_hours_by_level:
            return self.holiday_hours_by_level[level]
        return self.holiday_hours_by_week.get(week or _ZERO, self.holiday_hours)
