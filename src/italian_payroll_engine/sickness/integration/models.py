"""Sickness rule models for CCNL contracts."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.leave.term.models import TermLeaveBank
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.base.normal.types import CountedIndemnity
from italian_payroll_engine.sickness.comporto.diagnosis.models import (
    DiagnosisProtection,
)
from italian_payroll_engine.sickness.comporto.disability.models import (
    DisabilityExtension,
)
from italian_payroll_engine.sickness.comporto.minimum.models import LastPeriodMinimum
from italian_payroll_engine.sickness.comporto.models import (
    ComportoBand,
    ComportoWindow,
    check_windows,
)
from italian_payroll_engine.sickness.event.models import EventPay, YearBandPay
from italian_payroll_engine.sickness.holiday.models import SicknessHoliday
from italian_payroll_engine.sickness.hospital.inpatient.models import InpatientTreatment
from italian_payroll_engine.sickness.integration.band.models import (
    IndemnityAdditions,
    SicknessDayBand,
)
from italian_payroll_engine.sickness.integration.condition.models import (
    CarenzaByEvent,
    ShortAbsenceReduction,
)
from italian_payroll_engine.sickness.integration.contract.models import (
    ContractShareComporto,
)
from italian_payroll_engine.sickness.integration.cumulation.models import (
    SicknessCumulation,
)
from italian_payroll_engine.sickness.integration.entitlement.models import (
    SicknessEntitlement,
)
from italian_payroll_engine.sickness.integration.hourly.rules import (
    HourlyEmployerIntegration,
)
from italian_payroll_engine.sickness.integration.share.models import FixedTermDailyShare
from italian_payroll_engine.sickness.integration.tier.models import SicknessTier
from italian_payroll_engine.sickness.owed.models import OwedSickPay
from italian_payroll_engine.sickness.pay.site_allowance.models import (
    HospitalDailyAllowance,
)
from italian_payroll_engine.sickness.pay.tuberculosis.models import (
    TuberculosisAllowance,
)
from italian_payroll_engine.sickness.short.models import ShortSicknessDeductions

_ONE = Decimal(1)
#: The default comporto of one illness; another one is a rule of the episode.
_DEFAULT_MAX_DAYS = 180


class SicknessRules(BaseModel):
    """Layer 3 rules for sick leave (malattia ordinaria) integration.

    What the CCNL adds to the INPS indemnity of the bundled rate file:
    ``carenza_integration_rate`` and ``full_pay_integration_rate`` on top.

    The CCNL tier and the comporto are counted either on the days of one
    episode and the relapses it continues (``tiers`` and
    ``max_duration_days``), or over the sickness of several episodes
    (``cumulation``); a rule sets one model, not both.

    Attributes:
        carenza_integration_rate: Fraction of gross daily pay the company
            covers during the waiting period (days 1-``carenza_days``).  With
            ``cumulation`` the waiting day takes the lower of this rate and
            the rate of the day.
        full_pay_integration_rate: Target fraction of gross daily pay the
            worker should receive during INPS-covered days.  The company
            pays the difference above the INPS indemnity.  The flat rate
            without ``tiers`` or the cumulated history.
        inps_only_below_headcount: Employer size below which the flat
            post-waiting-day top-up is not due, if the clause sets a threshold.
        tiers: Optional list of month-gated integration tiers for CCNLs
            that reduce the rate after months of sickness.
        day_bands: Day-gated integration bands, for CCNLs that set the rate
            by the day of the episode, before any tier.
        entitlement: From when the CCNL pays, by service and length.
        serious_day_bands: Rates of the added days of a serious illness.
        excluded_treatment_days: Stated treatment days are out of the comporto.
        comporto_chain_hospital_excluded: Hospital stays do not use days of
            the episode and its relapses, independently of any rolling window.
        comporto_calendar_year: Whether ``max_duration_days`` counts the
            sick days of every episode of the calendar year of the day
            (Commercio Art. 186: 180 days "in un anno solare") instead of
            the days of one episode.
        integration_year_days: Sick days of the calendar year, every
            episode summed, the CCNL integrates; a later day of the year has
            no integration and no carenza, the comporto unchanged (Pulizia
            artigianato art. 44: "180 giorni nell'anno solare").
        integration_year_hospital_exempt: Whether the days of a hospital
            stay neither count towards ``integration_year_days`` nor lose
            the integration past it (CED apprentices, accordo 2012 art. 17).
        vertical_window_proportional: Scale a day-based comporto and its
            lookback by agreed vertical hours relative to full-time annual hours.
        comporto_windows: Comporto summed over the months before the day,
            by seniority, on top of ``max_duration_days`` for one illness.
        continuous_comporto_days: Unbroken absence past which a notice says so.
        comporto_bands: Comporto of one illness by seniority, in place of
            ``max_duration_days`` (ABI Art. 66 c. 1).
        comporto_by_equity: The CCNL sets no window and the law none (art.
            2110 c. 2 c.c.: equity): separate episodes are a declared
            residual, ``sickness_cumulation_equity``.
        comporto_per_illness: The comporto is of each illness and the
            relapses it continues, separate illnesses never summed (ABI Art.
            66 c. 1, whose c. 2 offers the summed counting instead).
        window_alternative: Windows the employer may count instead
            (``EmployerProfile.sickness_window_counting``, ABI Art. 66 c. 2:
            the 48 months before the last day of absence).
        last_period_minimum: Statutory pay the last illness keeps past the
            comporto of ``comporto_windows`` (ABI Art. 66 c. 3), if any.
        carenza_by_event: Lower carenza from the n-th event of the year.
        short_absences: Lower pay of the waiting days of a short illness after
            many absences in the year before, under a comporto window.
        event_pay: The whole pay by the event, or by the sick day, of the year.
        full_pay_certified_events: Pay the full target for a certified hospital
            or serious illness event despite the ordinary waiting and pay bands.
        full_from_first_day_over: An illness longer than this many days pays
            every day in full, overriding the short-illness bands and carenza.
        full_from_first_day_until: Last day the retroactive full pay covers.
        disabled_comporto_days: Comporto of a certified disabled worker.
        disability_extension: Episode-specific certified disability protection
            and employer-paid limit, or without ``protected_days`` the days added
            to each comporto of a certified disabled worker, in place of
            ``disabled_comporto_days``; absent for contracts without the clause.
        carenza_min_days: The carenza is paid only when the sickness lasts more
            than this many calendar days (FIPE art. 190), ``None`` always.
        carenza_first_day_min_days: The first waiting day is paid only when
            the sickness lasts more than this many calendar days (Turismo
            art. 228 c. 5); ``None`` pays it as the others.
        post_inps_max_episodes: Maximum distinct sicknesses touching a calendar
            year for integration after the statutory annual INPS cap, counting
            relapses in the same illness (AIOP-ARIS Art. 43). Serious illness
            and certified protected days follow their own rules.
        post_inps_therapy_only_exempt: Exclude a spell of exclusively certified
            life-saving therapy days from the post-INPS illness count.
        post_inps_certified_days_only: Allow only certified therapy dates to
            bypass the post-INPS illness limit, not a bare serious illness flag.
        integration_follows_indemnity: No integration of an indemnity INPS denies,
            nor of the part it does not pay in hospital (Turismo art. 228 cc. 4-5).
        waiting_days_follow_indemnity: With it, no waiting day either.
        seasonal_advanced: Whether the employer advances the INPS indemnity to
            a seasonal worker too (:mod:`..seasonal.rules`); ``None``: not read.
        max_duration_days: Calendar days after which sick leave exceeds the
            comporto period; the days beyond it are not modelled.
        cumulation: Treatment chain, comporto window and seniority bands of
            a CCNL that counts the sickness of several episodes.
        net_basis: The rates are of the net daily pay (Commercio Art. 187):
            the INPS share, free of contributions, is grossed up by the
            worker's INPS rate before the company tops it up.
        counted_indemnity: The part of the INPS share set against the target.
        apprentices_excluded: The company owes apprentices no integration
            and no carenza (Commercio Art. 187: "né agli apprendisti").
        site_allowance_code: Code of the caller-stated monthly site allowance;
            ``None`` disables the rule. Only this marked allowance is affected.
        site_allowance_paid_days: Last episode day with the full allowance.
        site_allowance_unpaid_until: Last episode day subject to the cut;
            ``None`` means no upper boundary.
        site_allowance_provenance: Source of the episode-day boundaries.
        hospital_daily_allowance: Daily allowance separate from sickness integration.
        tuberculosis_allowance: Monthly sum of a worker with tuberculosis past the
            comporto, while the job is kept.
        no_fund_additions: Additions to indemnity where no regional fund exists.
        hospital_employer_share: Share of the gross daily pay the employer
            pays on each day of a hospital stay within the comporto: on top
            of the INPS share of an indemnified day, at least this share on a
            waiting day (Commercio art. 54 b); ``None`` without it.
        after_probation: The CCNL treatment starts after the periodo di
            prova (``EmploymentPeriod.probation_until``; Commercio Art. 54:
            "a decorrere dal superamento del periodo di prova"): a day of it has
            the INPS share alone; ``apprentices`` for them only (UNEBA art. 22).
        hourly_employer_integration: Direct employer coefficients on a
            separate hourly base and one sixth of contracted weekly hours,
            independent of the INPS daily quota and statutory indemnity.
        employer_share: Share of the daily pay the employer adds to the
            INPS indemnity it pays, in place of a target rate (Pubblici
            esercizi art. 250: 28%); none when INPS pays nothing.  A holiday
            of ``holiday`` reaches its own target all the same.
        rate_of_integration: Whether a rate below the full pay is a share of
            the integration up to the full pay, not of the pay (Esercizi
            cinematografici art. 64: "il 50% della integrazione datoriale").
        annual_daily_share: Additional employer fraction of the contractual
            daily wage, including waiting days, if illness is recognized and
            exceeds ``daily_share_min_days``. The episode states the wage on
            the first of ``daily_share_reference_month`` of the day's year.
        daily_share_min_days: Length the illness must exceed for retroactive pay.
        daily_share_annual_max_days: Maximum paid days across episodes per year.
        daily_share_reference_month: Month whose first day's wage applies.
        fixed_term_daily_share: The share of a fixed-term worker, if any.
        reference_wage_base: The rates are shares of the contractual daily
            wage of the episode (``contractual_daily_wage_by_year``) on the
            days INPS pays, not of the pay quota: the employer pays the
            target less the INPS share (Cooperative agricole art. 63: "un
            trattamento minimo nella misura dell'80%").
        extra_legem_fund: A cassa extra legem pays the integration to the
            workers of a member employer
            (``EmployerProfile.extra_legem_fund_member``), the employer
            otherwise (Cooperative agricole art. 12 c)).
        permanent_only: As a rule of a worker category, it covers only the
            permanent contracts (Tabacco art. 34: "l'impiegato con rapporto
            a tempo indeterminato"); the others keep the general rule.
        inps_regime: Id of the INPS indemnity regime of the workers of the
            CCNL
            (:class:`~italian_payroll_engine.sickness.indemnity.models.SickPayRegime`),
            e.g. ``pubblici_esercizi`` (80% for the whole sickness);
            ``None`` for the general bands.
        daily_divisor_method: Daily quota of a sick day when not the
            absence rules' (lavoro domestico: calendar days, in thirtieths).
        holiday: The target of a national holiday in the sickness.
        owed: Elements out of the treatment, and its loss by a missed check.
        individual_accessory_pay_codes: Caller-supplied monthly element codes
            explicitly identified as accessory by this agreement.
        hospital_convalescence_preserves_accessory: Certified post-hospital
            convalescence retains accessory pay when the agreement equates
            it to hospitalisation for pay.
        short_absence_deductions: Deductions and double counting of the
            short events of a year (Igiene ambientale art. 43 G), applied
            when the employer states the option; ``None`` for none.
        provenance: Links this rule to its CCNL article.
        changes: The rules a later agreement puts in force from a date, in
            date order (RSA AIOP art. 43 of 10 December 2026: 90% and 100%
            from its effects, 11 December 2026); :meth:`in_force` picks
            those of a day.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    carenza_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    first_training_year_waiting_rate: Decimal | None = Field(default=None, ge=0, le=1)
    full_pay_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    inps_only_below_headcount: int | None = Field(default=None, gt=0)
    tiers: tuple[SicknessTier, ...] = Field(default=())
    day_bands: tuple[SicknessDayBand, ...] = Field(default=())
    entitlement: SicknessEntitlement | None = None
    serious_day_bands: tuple[SicknessDayBand, ...] = Field(default=())
    service_cause_full_pay: bool = False
    first_days_without_accessory_pay: int | None = Field(default=None, ge=1)
    individual_accessory_pay_codes: tuple[str, ...] = ()
    hospital_convalescence_preserves_accessory: bool = False
    medical_visit_hours_limit: Decimal | None = Field(default=None, gt=0)
    medical_visit_hourly_divisor: Decimal | None = Field(default=None, gt=0)
    medical_visit_level_codes: tuple[str, ...] = ()
    medical_visit_provenance: RuleProvenance | None = None
    medical_visit_fixed_term_bank: TermLeaveBank | None = None
    site_allowance_code: str | None = None
    site_allowance_paid_days: int | None = Field(default=None, ge=1)
    site_allowance_unpaid_until: int | None = Field(default=None, ge=1)
    site_allowance_provenance: RuleProvenance | None = None
    hospital_daily_allowance: HospitalDailyAllowance | None = None
    tuberculosis_allowance: TuberculosisAllowance | None = None
    service_cause_provenance: RuleProvenance | None = None
    serious_therapy_only: bool = False
    other_serious_comporto_days: int | None = Field(default=None, ge=1)
    therapy_comporto_days: int | None = Field(default=None, ge=1)
    other_serious_provenance: RuleProvenance | None = None
    serious_therapy_provenance: RuleProvenance | None = None
    excluded_treatment_days: bool = False
    comporto_chain_hospital_excluded: bool = False
    comporto_calendar_year: bool = False
    integration_year_days: int | None = Field(default=None, ge=1)
    integration_year_hospital_exempt: bool = False
    inpatient_treatment: InpatientTreatment | None = None
    prior_net_pay_provenance: RuleProvenance | None = None
    normal_waiting_until_days: int | None = Field(default=None, ge=1)
    normal_waiting_provenance: RuleProvenance | None = None
    comporto_windows: tuple[ComportoWindow, ...] = ()
    diagnosis_protection: DiagnosisProtection | None = None
    vertical_window_proportional: bool = False
    comporto_bands: tuple[ComportoBand, ...] = ()
    continuous_comporto_days: int | None = Field(default=None, ge=1)
    comporto_by_equity: bool = False
    comporto_per_illness: bool = False
    window_alternative: tuple[ComportoWindow, ...] = ()
    last_period_minimum: LastPeriodMinimum | None = None
    carenza_by_event: CarenzaByEvent | None = None
    short_absences: ShortAbsenceReduction | None = None
    event_pay: EventPay | YearBandPay | None = None
    full_pay_certified_events: bool = False
    full_from_first_day_over: int | None = Field(default=None, ge=1)
    full_from_first_day_until: int | None = Field(default=None, ge=1)
    disabled_comporto_days: int | None = Field(default=None, ge=1)
    serious_comporto_days: int | None = Field(default=None, ge=1)
    fixed_term_comporto_share: ContractShareComporto | None = None
    carenza_min_days: int | None = Field(default=None, ge=1)
    carenza_first_day_min_days: int | None = Field(default=None, ge=1)
    integration_follows_indemnity: bool = False
    post_inps_max_episodes: int | None = Field(default=None, ge=1)
    post_inps_therapy_only_exempt: bool = False
    post_inps_certified_days_only: bool = False
    waiting_days_follow_indemnity: bool = False
    seasonal_advanced: bool | None = None
    max_duration_days: int = Field(default=_DEFAULT_MAX_DAYS, ge=1)
    single_episode_comporto_days: int | None = Field(default=None, ge=1)
    single_episode_comporto_provenance: RuleProvenance | None = None
    cumulation: SicknessCumulation | None = None
    net_basis: bool = False
    counted_indemnity: CountedIndemnity = CountedIndemnity.WHOLE
    apprentices_excluded: bool = False
    hospital_employer_share: Decimal | None = Field(default=None, gt=0, le=1)
    after_probation: bool | Literal["apprentices"] = False
    permanent_only: bool = False
    employer_share: Decimal | None = Field(default=None, ge=0, le=1)
    no_fund_additions: IndemnityAdditions | None = None
    rate_of_integration: bool = False
    hourly_employer_integration: HourlyEmployerIntegration | None = None
    annual_daily_share: Decimal | None = Field(default=None, ge=0, le=1)
    daily_share_min_days: int | None = Field(default=None, ge=1)
    daily_share_annual_max_days: int | None = Field(default=None, ge=1)
    daily_share_reference_month: int | None = Field(default=None, ge=1, le=12)
    fixed_term_daily_share: FixedTermDailyShare | None = None
    reference_wage_base: bool = False
    extra_legem_fund: bool = False
    inps_regime: str | None = None
    daily_divisor_method: DailyDivisorMethod | None = None
    holiday: SicknessHoliday | None = None
    owed: OwedSickPay | None = None
    short_absence_deductions: ShortSicknessDeductions | None = None
    provenance: RuleProvenance | None = None
    changes: tuple[SicknessRulesChange, ...] = ()
    disability_extension: DisabilityExtension | None = None

    def in_force(self, day: date) -> SicknessRules:
        """Return the rules in force on ``day``.

        Returns:
            The rules of the last change from ``day`` or before, else these
            rules without their changes.
        """
        current = next(
            (c.rules for c in reversed(self.changes) if c.valid_from <= day), None
        )
        return current or self.model_copy(update={"changes": ()})

    @property
    def counts_the_year(self) -> bool:
        """Whether a count of the rules starts on 1 January of the year."""
        return (
            self.comporto_calendar_year
            or self.integration_year_days is not None
            or self.carenza_by_event is not None
            or self.event_pay is not None
        )

    @model_validator(mode="after")
    def _one_waiting_count(self) -> Self:
        if self.short_absences is None:
            return self
        other = self.cumulation or self.carenza_by_event or self.event_pay
        if (
            self.short_absences.counted_year != "previous"
            or other is not None
            or not self.comporto_windows
        ):
            msg = (
                "short_absences outside a cumulation count the previous year, "
                "with comporto_windows and no other count of the waiting days"
            )
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _one_model(self) -> Self:
        if self.annual_daily_share is not None and (
            self.daily_share_min_days is None
            or self.daily_share_annual_max_days is None
            or self.daily_share_reference_month is None
        ):
            msg = (
                "an annual daily share requires a minimum duration, "
                "annual cap and reference month"
            )
            raise ValueError(msg)
        days = [c.valid_from for c in self.changes]
        if days != sorted(set(days)) or any(c.rules.changes for c in self.changes):
            msg = "sickness changes are distinct, in date order, and change once"
            raise ValueError(msg)
        check_windows(self.comporto_windows)
        check_windows(self.comporto_bands)
        check_windows(self.window_alternative)
        per_episode = (
            self.tiers
            or self.day_bands
            or self.comporto_calendar_year
            or self.integration_year_days is not None
            or self.comporto_windows
            or self.comporto_bands
            or self.carenza_by_event is not None
            or self.max_duration_days != _DEFAULT_MAX_DAYS
        )
        if self.cumulation is not None and per_episode:
            msg = (
                "sickness rules with a cumulation count the tier and the "
                "comporto over it: drop tiers and max_duration_days"
            )
            raise ValueError(msg)
        return self


class SicknessRulesChange(BaseModel):
    """The sickness rules a later agreement puts in force from a date."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    rules: SicknessRules


SicknessRules.model_rebuild()
