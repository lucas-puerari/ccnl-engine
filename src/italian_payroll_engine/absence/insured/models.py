"""The indemnities of the absences an insurer pays, and the CCNL top-up.

During a maternity leave INPS pays 80% of the daily pay (D.Lgs. 151/2001
art. 22); after a work injury the employer pays the injury day and a
waiting period and INAIL pays from the fourth day (D.P.R. 1124/1965 artt.
68 and 73).  The statutory measures are :class:`InsuredAbsenceRates`, one
bundled table; what a CCNL adds is :class:`InsuredAbsenceRules`, in its
work rules.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.insured.extraordinary.models import (
    ExtraordinaryLeaveRates,
    YearCeiling,
)
from italian_payroll_engine.absence.insured.injury.models import (
    InjuryIntegrationBand,
    InjuryRules,
)
from italian_payroll_engine.absence.insured.maternity.holiday.rules import (
    MaternityHoliday,
)
from italian_payroll_engine.absence.insured.maternity.models import MaternityRules
from italian_payroll_engine.absence.insured.parental.models import ParentalRates
from italian_payroll_engine.absence.insured.parental.top_up.rules import (
    ParentalTopUp,
)
from italian_payroll_engine.absence.insured.paternity.models import PaternityRules
from italian_payroll_engine.absence.insured.payer.models import InjuryAdvanceShare
from italian_payroll_engine.absence.insured.permit.models import (
    MarriageLeaveRates,
    MarriageLeaveRules,
    MedicalPermitRates,
    MedicalPermitRules,
)
from italian_payroll_engine.absence.insured.public.models import EmployerPaidLeave
from italian_payroll_engine.absence.insured.recall.models import (
    MilitaryRecallRates,
    MilitaryRecallRules,
)
from italian_payroll_engine.absence.insured.support.models import WageSupportRules
from italian_payroll_engine.absence.insured.violence.models import (
    GenderViolenceRates,
    GenderViolenceRules,
)
from italian_payroll_engine.absence.insured.weather.farm.models import FarmStopRules
from italian_payroll_engine.absence.insured.weather.models import (
    WageGuaranteeRates,
    WeatherStopRules,
)
from italian_payroll_engine.provenance.ruleset.models import RulesetIdentity
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = [
    "ExtraordinaryLeaveRates",
    "InjuryAdvanceShare",
    "InjuryBand",
    "InjuryIntegrationBand",
    "InjuryRates",
    "InjuryRules",
    "InsuredAbsenceRates",
    "InsuredAbsenceRules",
    "MaternityHoliday",
    "MaternityRates",
    "MaternityRules",
    "ParentalTopUp",
    "RestPermitRates",
    "YearCeiling",
]

#: A share of the pay, above zero and up to one.
type Share = Annotated[Decimal, Field(gt=Decimal(0), le=Decimal(1))]


class MaternityRates(BaseModel):
    """INPS maternity indemnity (D.Lgs. 151/2001 artt. 22-23).

    Attributes:
        indemnity_rate: Share of the daily pay INPS pays, 80%.
        daily_divisor: Days the pay of the month before is divided by, 30.
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indemnity_rate: Share
    daily_divisor: int = Field(ge=1)
    provenance: RuleProvenance


class PaternityRates(BaseModel):
    """INPS indemnity of the compulsory paternity leave (D.Lgs. 151/2001).

    Attributes:
        indemnity_rate: Share of the daily pay INPS pays, 100% (art. 29).
        daily_divisor: Days the pay of the month before is divided by, 30
            (art. 23, which art. 29 applies).
        days: Working days of the leave, 10 (art. 27-bis c. 1).
        multiple_birth_days: Working days for a multiple birth, 20 (c. 2).
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indemnity_rate: Share
    daily_divisor: int = Field(ge=1)
    days: int = Field(ge=1)
    multiple_birth_days: int = Field(ge=1)
    provenance: RuleProvenance


class RestPermitRates(BaseModel):
    """INPS indemnity of a rest or a permit of Capo V D.Lgs. 151/2001.

    Attributes:
        indemnity_rate: Share of the pay of the rest or permit INPS pays,
            100% (art. 43 c. 1, which art. 33 c. 4 L. 104/1992 applies to
            the permits to assist a disabled person).
        provenance: Source of the measure.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    indemnity_rate: Share
    provenance: RuleProvenance


class InjuryBand(BaseModel):
    """An INAIL indemnity rate from a day of the inability.

    Attributes:
        day_from: Day counted from the injury day (the injury day is 0).
        rate: Share of the daily base INAIL pays from that day.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    day_from: int = Field(ge=1)
    rate: Share


class InjuryRates(BaseModel):
    """Statutory pay of a temporary inability after a work injury.

    Attributes:
        injury_day_rate: Share of the pay the employer pays for the injury
            day (art. 73: in full).
        carenza_days: Days after the injury day the employer pays (art. 73).
        carenza_rate: Share of the pay of each of those days (60%), unless
            the CCNL pays more.
        bands: INAIL rates from their first day, in day order.
        weekly_days: Days the weekly earnings are divided by for the daily
            base (art. 116 c. 2: the sixth part).
        provenance: Source of the measures.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    injury_day_rate: Share
    carenza_days: int = Field(ge=0)
    carenza_rate: Share
    bands: tuple[InjuryBand, ...] = Field(min_length=1)
    weekly_days: int = Field(ge=1)
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_bands(self) -> Self:
        days = [b.day_from for b in self.bands]
        if days != sorted(set(days)) or days[0] != self.carenza_days + 1:
            msg = (
                "injury bands must start the day after the waiting period and "
                f"be in day order; got {days}"
            )
            raise ValueError(msg)
        return self

    def rate_on(self, day: int) -> Decimal:
        """Return the INAIL rate of day ``day`` after the injury day.

        Returns:
            The rate of the last band starting on or before ``day``.
        """
        return next(b.rate for b in reversed(self.bands) if b.day_from <= day)


class InsuredAbsenceRates(BaseModel):
    """The statutory indemnities of the bundle.

    Attributes:
        maternity: The INPS maternity indemnity.
        paternity: The INPS indemnity of the compulsory paternity leave.
        gender_violence: The INPS indemnity of the gender-violence leave.
        military_recall: The indemnity of a recall to arms.
        parental: The INPS indemnity of the parental leave.
        disability_permit: The INPS indemnity of the L. 104/1992 permits.
        medical_permit: The INPS indemnity of the hours of L. 106/2025.
        marriage_leave: The INPS allowance of the marriage leave.
        nursing_rest: The INPS indemnity of the daily rests of the first
            year of a child (artt. 39-41).
        extraordinary_leave: The INPS indemnity of the extraordinary leave.
        injury: The pay of a temporary inability after a work injury.
        wage_guarantee: The INPS integration of the hours the weather stops.
        ruleset: Identity of the data file.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    maternity: MaternityRates
    paternity: PaternityRates
    gender_violence: GenderViolenceRates
    military_recall: MilitaryRecallRates
    parental: ParentalRates
    disability_permit: RestPermitRates
    medical_permit: MedicalPermitRates
    marriage_leave: MarriageLeaveRates
    nursing_rest: RestPermitRates
    extraordinary_leave: ExtraordinaryLeaveRates
    injury: InjuryRates
    wage_guarantee: WageGuaranteeRates
    ruleset: RulesetIdentity | None = None


class InsuredAbsenceRules(BaseModel):
    """The CCNL treatment of the absences an insurer pays.

    ``maternity``, ``injury`` and ``parental`` are the top-ups and the
    treatment the CCNL adds to INPS and INAIL; ``None`` when it adds nothing.
    ``parental_father`` replaces ``parental`` for a leave the father takes.
    ``parental_none`` is the clause by which the CCNL states that it adds
    nothing to the INPS indemnity of the parental leave (Pubblici esercizi
    art. 199 c. 12: "Nessuna indennità è dovuta dal datore di lavoro per
    tutto il periodo di congedo [...] parentale"), so that the statutory
    amounts are the whole treatment; ``None`` when the bundle records none.
    ``parental_unpaid`` is the clause by which the parental leave is time off
    without any pay, indemnity or accrual (Lavoro domestico art. 25 c. 7).
    ``inps_pays_directly`` is the provision by which INPS pays the worker the
    indemnities of the maternity, paternity and gender-violence leave itself
    (D.L. 663/1979 art. 1 c. 6 for domestic work): the payslip carries the
    deduction of the days alone.  ``None`` when the employer advances them.
    ``seasonal_advanced`` whether the employer advances them to a seasonal
    worker too (:mod:`italian_payroll_engine.sickness.seasonal.rules`); ``None``: the
    clause has not been read.
    ``gender_violence`` the days the CCNL adds to the leave of art. 24
    D.Lgs. 80/2015, paid by the employer; ``military_recall`` what a recall
    to arms does to the employment; ``medical_permit`` the top-up of the hours
    of L. 106/2025; ``marriage_leave`` the pay of the marriage leave, for a
    CCNL whose operai INPS owes the allowance to; ``weather_stop`` the hours a
    building site stops for the weather; ``farm_stop`` the days of CISOA of a
    farm worker.  ``legacy_section_injury``
    replaces ``injury`` for an employer of the legacy section
    (``EmployerProfile.legacy_section_applicable``; Logistica viaggianti:
    art. 77 of section two, art. 63 B 5 bis for the others).
    ``paternity_full_pay`` the clause by which the employer brings the days
    of the compulsory paternity leave INPS pays to the whole pay
    (Telecomunicazioni art. 38 c. 10: "una indennità pari al 100% della
    retribuzione"); ``None`` leaves the INPS indemnity alone.
    ``employer_paid`` the leaves a public administration pays itself, one
    clause each.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    maternity: MaternityRules | None = None
    injury: InjuryRules | None = None
    legacy_section_injury: InjuryRules | None = None
    parental: ParentalTopUp | None = None
    parental_father: ParentalTopUp | None = None
    parental_none: RuleProvenance | None = None
    parental_unpaid: RuleProvenance | None = None
    inps_pays_directly: RuleProvenance | None = None
    seasonal_advanced: bool | None = None
    paternity: PaternityRules | None = None
    paternity_full_pay: RuleProvenance | None = None
    gender_violence: GenderViolenceRules | None = None
    violence_maternity_floor: RuleProvenance | None = None
    military_recall: MilitaryRecallRules | None = None
    medical_permit: MedicalPermitRules | None = None
    marriage_leave: MarriageLeaveRules | None = None
    wage_support: WageSupportRules | None = None
    weather_stop: WeatherStopRules | None = None
    farm_stop: FarmStopRules | None = None
    employer_paid: tuple[EmployerPaidLeave, ...] = ()

    @model_validator(mode="after")
    def _check_direct(self) -> Self:
        tops_up = (
            self.maternity
            or self.paternity
            or self.paternity_full_pay
            or self.gender_violence
        )
        if self.inps_pays_directly is not None and tops_up is not None:
            msg = "no top-up is modelled on an indemnity INPS pays directly"
            raise ValueError(msg)
        if self.violence_maternity_floor is not None and (
            self.maternity is None or self.gender_violence is not None
        ):
            msg = "violence maternity floor needs maternity terms and statutory days"
            raise ValueError(msg)
        if len({c.leave for c in self.employer_paid}) < len(self.employer_paid):
            msg = "employer_paid holds one clause for each leave"
            raise ValueError(msg)
        return self
