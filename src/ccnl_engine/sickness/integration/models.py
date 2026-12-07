"""Sickness rule models for CCNL contracts."""

import itertools
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.sickness.comporto.chain import ChainComporto
from ccnl_engine.sickness.comporto.minimum import LastPeriodMinimum
from ccnl_engine.sickness.comporto.models import (
    ComportoBand,
    ComportoWindow,
    HospitalComportoRule,
    ProlongedComporto,
    check_windows,
)
from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.sickness.holiday.models import SicknessHoliday
from ccnl_engine.sickness.integration.band.models import SicknessDayBand
from ccnl_engine.sickness.integration.condition.models import (
    CarenzaByEvent,
    HospitalStayRule,
    SeriousIllnessRule,
    ShortAbsenceReduction,
)
from ccnl_engine.sickness.integration.hourly import HourlyEmployerIntegration
from ccnl_engine.sickness.integration.share import FixedTermDailyShare
from ccnl_engine.sickness.short.models import ShortSicknessDeductions

_ONE = Decimal(1)


class SicknessTier(BaseModel):
    """One month-gated sick-pay integration tier.

    When the total sick days in the episode fall within
    ``[month_from, month_until)`` calendar months (30 days each), the
    ``integration_rate`` applies instead of ``full_pay_integration_rate``.
    Tiers are evaluated in descending order of ``month_from``; the first
    matching tier wins.  Use :attr:`SicknessRules.full_pay_integration_rate`
    as the flat fallback when no tier matches or when cumulative context is
    not available.

    Attributes:
        month_from: First month (1-indexed) in which this tier applies.
        month_until: First month in which this tier no longer applies
            (exclusive upper bound).  ``None`` means open-ended.
        integration_rate: Target fraction of gross daily pay for this tier.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month_from: int = Field(ge=1)
    month_until: int | None = Field(default=None, ge=2)
    integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))


class SicknessSeniorityBand(BaseModel):
    """Sick-pay entitlement of the workers of one seniority band.

    Attributes:
        seniority_months_from: Completed months of seniority from which the
            band applies; ``0`` for the first band.
        full_pay_days: Calendar days of the treatment chain paid at
            :attr:`SicknessRules.full_pay_integration_rate`; the later days
            are paid at :attr:`SicknessCumulation.reduced_integration_rate`.
        comporto_days: Calendar days of sickness within the window the job
            is kept for (comporto breve); the days past it are outside what
            the CCNL integrates.
        window_months: Months of the window of the band, when the CCNL
            counts each band over its own (Logistica Confetra art. 63 c. 8:
            24 months up to 5 years of seniority, 30 above); ``None`` takes
            :attr:`SicknessCumulation.window_years`.
        window_days: Days of the window of the band, counted back from the
            day, that day included, in place of months (Autostrade art. 21
            c. 8: "nei 547 giorni continuativi precedenti").
        pay_window_months: Months of the window the full and reduced pay
            are counted over, shorter than the comporto's (Energia art. 47:
            "5,5 mensilità nell'arco di 9 mesi consecutivi", comporto 9 mesi
            in un anno); ``None`` counts them over the comporto window.
        steps: Rates of the days of the count past the full-pay days, by
            day of the count (PA comparti: 90% for the next 3 months, 50%
            for the next 6); a day in no step takes
            :attr:`SicknessCumulation.reduced_integration_rate`.
        serious_comporto_days: Comporto of a serious illness the CCNL
            extends (Concia art. 60 B: 2, 3, 4 months more), ``None``
            when it does not.
        serious_full_pay_days: Full-pay days within the same window when
            the serious comporto applies (Poste Art. 41 II: 730).
        single_comporto_days: Comporto of one illness and the relapses it
            continues, shorter than the window's (Orafi art. 35: 183 of 274);
            a serious illness reaches ``serious_comporto_days`` if longer.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    seniority_months_from: int = Field(ge=0)
    full_pay_days: int = Field(ge=1)
    comporto_days: int = Field(ge=1)
    serious_comporto_days: int | None = Field(default=None, ge=1)
    serious_full_pay_days: int | None = Field(default=None, ge=1)
    single_comporto_days: int | None = Field(default=None, ge=1)
    window_months: int | None = Field(default=None, ge=1)
    window_days: int | None = Field(default=None, ge=1)
    pay_window_months: int | None = Field(default=None, ge=1)
    steps: tuple[SicknessDayBand, ...] = ()

    @model_validator(mode="after")
    def _steps_after_full_pay(self) -> Self:
        if any(step.day_from <= self.full_pay_days for step in self.steps):
            msg = (
                f"steps must start after the {self.full_pay_days} full-pay days; "
                f"got {[step.day_from for step in self.steps]}"
            )
            raise ValueError(msg)
        return self

    def step_rate(self, count: int) -> Decimal | None:
        """Return the rate of day ``count`` of the count, if a step holds it.

        Returns:
            The rate of the first step holding ``count``, ``None`` otherwise.
        """
        return next((s.integration_rate for s in self.steps if s.holds(count)), None)


class SicknessCumulation(BaseModel):
    """Sick pay and comporto counted over the sickness of several episodes.

    The treatment chain sums the sick days of consecutive episodes until one
    starts at least :attr:`reset_after_days` calendar days after the return
    to work; the comporto sums the sick days within the
    :attr:`window_years` that end on the day considered.  Without
    ``reset_after_days`` the full-pay days are counted over the same window
    as the comporto (CCNL lavoro domestico Art. 27 c. 7: "per un massimo di
    8, 10, 15 giorni complessivi nell'anno").

    Attributes:
        window_years: Years of sickness the comporto is counted over.
        reset_after_days: Calendar days of work after which a new episode
            starts a new treatment chain; ``None`` counts the full-pay days
            over the window.
        reduced_integration_rate: Rate of the days of the chain past the
            full-pay days of the band.
        bands: Seniority bands, in increasing seniority; the first starts
            at ``0`` months.
        short_absences: Reduction of repeated short absences, if any.
        hospital_stay: Hospital stays paid in full within the reduced days,
            if the CCNL says so.
        serious_illness: Treatment of a particularly serious illness, if
            the CCNL has one.
        hospital_comporto: Hospital stays left out of the comporto, if the
            CCNL says so.
        hospital_excluded_from_counts: Whether hospital days are excluded
            from both the rolling sick-pay count and the comporto count.
        fixed_term_comporto_days: Comporto of a fixed-term worker, when the
            CCNL caps it below the band's (Alimentari art. 47: 4 months).
        hospital_restart_day: Day of a hospital stay from which the
            treatment starts anew (Concia art. 60 C: "Il trattamento
            economico suindicato ricomincia ex novo [...] dal 16° giorno di
            ricovero ospedaliero"); ``None`` when the CCNL has no such rule.
        restart_after_full_pay_months: Months after the end of the full
            pay from which a new episode starts the treatment anew (Concia
            art. 60 C: "assenza per malattia iniziata dopo dodici mesi dal
            giorno in cui è cessato il diritto al trattamento economico del
            100%"); ``None`` without such a rule.
        qualifying_kinds: Documented conditions eligible for extended limits;
            when empty, the general serious-illness flag decides as before.
        periodic_checks_outside_comporto: Whether the episodes of periodic
            checks (``SicknessEpisode.periodic_check``) are left out of the
            comporto (Concia art. 60 B).
        prolonged: The comporto prolungato some sickness histories reach
            in place of the band's comporto, if the CCNL has one.
        chain_limits: What a comporto over the chain adds (ANIA artt. 44
            and 46), if anything.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    window_years: int = Field(ge=1)
    reset_after_days: int | None = Field(default=None, ge=1)
    reduced_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    bands: tuple[SicknessSeniorityBand, ...] = Field(min_length=1)
    short_absences: ShortAbsenceReduction | None = None
    hospital_stay: HospitalStayRule | None = None
    serious_illness: SeriousIllnessRule | None = None
    hospital_comporto: HospitalComportoRule | None = None
    hospital_excluded_from_counts: bool = False
    hospital_restart_day: int | None = Field(default=None, ge=1)
    fixed_term_comporto_days: int | None = Field(default=None, ge=1)
    restart_after_full_pay_months: int | None = Field(default=None, ge=1)
    periodic_checks_outside_comporto: bool = False
    qualifying_kinds: frozenset[SeriousIllnessKind] = frozenset()
    comporto_over_chain: bool = False
    prolonged: ProlongedComporto | None = None
    chain_limits: ChainComporto | None = None

    @model_validator(mode="after")
    def _chain_needs_reset(self) -> Self:
        if self.comporto_over_chain and self.reset_after_days is None:
            msg = "comporto_over_chain needs reset_after_days"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _ordered_bands(self) -> Self:
        starts = [b.seniority_months_from for b in self.bands]
        full = [b.full_pay_days for b in self.bands]
        comporto = [b.comporto_days for b in self.bands]
        increasing = all(b > a for a, b in itertools.pairwise(starts)) and all(
            later >= earlier
            for values in (full, comporto)
            for earlier, later in itertools.pairwise(values)
        )
        if starts[0] != 0 or not increasing:
            msg = (
                "bands must start at 0 months, increase in seniority, never decrease"
                f" in full-pay or comporto days; got {starts}, {full}, {comporto}"
            )
            raise ValueError(msg)
        return self

    def band_of(self, months: int) -> SicknessSeniorityBand:
        """Return the band of a seniority of ``months`` completed months.

        Returns:
            The last band whose start is at most ``months``.
        """
        return [b for b in self.bands if b.seniority_months_from <= months][-1]


class SicknessRules(BaseModel):
    """Layer 3 rules for sick leave (malattia ordinaria) integration.

    Defines how the CCNL supplements the statutory INPS indemnity during
    illness.  The engine computes INPS indemnity from the bundled rate
    file; ``carenza_integration_rate`` and ``full_pay_integration_rate``
    determine the company's share on top.

    The CCNL tier and the comporto are counted either on the days of one
    episode and the relapses it continues (``tiers`` and
    ``max_duration_days``), or over the sickness of several episodes
    (``cumulation``); a rule sets one model, not both.

    Attributes:
        carenza_integration_rate: Fraction of gross daily pay the company
            covers during the waiting period (days 1-``carenza_days``).
            ``1.0`` = full pay; ``0.0`` = no company coverage.  With
            ``cumulation`` the waiting day takes the lower of this rate and
            the rate of the day.
        full_pay_integration_rate: Target fraction of gross daily pay the
            worker should receive during INPS-covered days.  The company
            pays the difference above the INPS indemnity.  ``1.0`` = 100%
            guaranteed by the CCNL (company tops up to full gross).
            Used as flat fallback when ``tiers`` is empty or cumulative
            context is unavailable.
        tiers: Optional list of month-gated integration tiers for CCNLs
            that reduce the integration rate after several months of
            sickness (e.g. 100% for months 1-9, 90% for months 10-12).
        day_bands: Day-gated integration bands, for CCNLs that set the rate
            by the day of the episode; a day in a band takes its rate
            before any tier.
        serious_day_bands: Override rates of the additional days of a
            documented serious illness; other days keep the ordinary rates.
        excluded_treatment_days: Leave stated qualifying treatment days out
            of the comporto, not out of the pay calculation.
        comporto_calendar_year: Whether ``max_duration_days`` counts the
            sick days of every episode of the calendar year of the day
            (Commercio Art. 186: 180 days "in un anno solare") instead of
            the days of one episode.
        comporto_windows: Comporto summed over the months before the day,
            by seniority, on top of ``max_duration_days`` for one illness.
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
        carenza_min_days: The carenza is paid only when the sickness lasts
            more than this many calendar days (Pubblici esercizi FIPE
            Art. 190: "qualora la durata della malattia superi i cinque
            giorni"); ``None`` pays it whatever the length.
        carenza_first_day_min_days: The first waiting day is paid only when
            the sickness lasts more than this many calendar days, the others
            whatever the length (Turismo Art. 228 c. 5: "a carico del
            lavoratore per il primo giorno [...] Nel caso però che la
            malattia sia riconosciuta per il periodo eccedente i detti tre
            giorni l'intero periodo di carenza sarà a carico del datore");
            ``None`` pays it as the other waiting days.
        max_duration_days: Number of calendar days after which sick leave
            exceeds the comporto period.  Days beyond this limit are not
            modelled by the engine.
        cumulation: Treatment chain, comporto window and seniority bands of
            a CCNL that counts the sickness of several episodes.
        net_basis: The rates are of the net daily pay (Commercio Art. 187):
            the INPS share, free of contributions, is grossed up by the
            worker's INPS rate before the company tops it up.
        apprentices_excluded: The company owes apprentices no integration
            and no carenza (Commercio Art. 187: "né agli apprendisti").
        hospital_employer_share: Share of the gross daily pay the employer
            pays on each day of a hospital stay within the comporto
            (``SicknessEpisode.hospital_stays``): on top of the INPS share of
            an indemnified day, and at least this share on a waiting day
            (Commercio Art. 54 b: "un'indennità a carico del datore di
            lavoro, pari al 60% della retribuzione lorda", "oltre a quanto
            previsto dalla legislazione vigente"); ``None`` without it.
        after_probation: The CCNL treatment starts after the periodo di
            prova (``EmploymentPeriod.probation_until``; Commercio Art. 54:
            "a decorrere dal superamento del periodo di prova"): a day of the
            probation has the INPS share alone.
        hourly_employer_integration: Direct employer coefficients on a
            separate hourly base and one sixth of contracted weekly hours,
            independent of the INPS daily quota and statutory indemnity.
        employer_share: Share of the daily pay the employer adds to the
            INPS indemnity it pays, in place of a target rate (Pubblici
            esercizi art. 250: 'una integrazione [...] pari al 28 per cento
            della retribuzione'); none when INPS pays nothing.
        annual_daily_share: Additional employer fraction of the contractual
            daily wage, including waiting days, if illness is recognized and
            exceeds ``daily_share_min_days``. The episode states the wage on
            the first of ``daily_share_reference_month`` of the day's year.
        daily_share_min_days: Length the illness must exceed for retroactive pay.
        daily_share_annual_max_days: Maximum paid days across episodes per year.
        daily_share_reference_month: Month whose first day's wage applies.
        fixed_term_daily_share: The share of a fixed-term worker, if any.
        permanent_only: As a rule of a worker category, it covers only the
            permanent contracts (Tabacco art. 34: "l'impiegato con rapporto
            a tempo indeterminato"); the others keep the general rule.
        inps_regime: Id of the INPS indemnity regime of the workers of the
            CCNL (:class:`~ccnl_engine.sickness.indemnity.models.SickPayRegime`),
            e.g. ``pubblici_esercizi`` (80% for the whole sickness);
            ``None`` for the general bands.
        daily_divisor_method: Daily quota of a sick day when not the
            absence rules' (lavoro domestico: calendar days, in thirtieths).
        holiday: The target of a national holiday in the sickness.
        short_absence_deductions: Deductions and double counting of the
            short events of a year (Igiene ambientale art. 43 G), applied
            when the employer states the option; ``None`` for none.
        provenance: Links this rule to its CCNL article.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    carenza_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    full_pay_integration_rate: Decimal = Field(ge=Decimal(0), le=Decimal(1))
    tiers: tuple[SicknessTier, ...] = Field(default=())
    day_bands: tuple[SicknessDayBand, ...] = Field(default=())
    serious_day_bands: tuple[SicknessDayBand, ...] = Field(default=())
    excluded_treatment_days: bool = False
    comporto_calendar_year: bool = False
    comporto_windows: tuple[ComportoWindow, ...] = ()
    comporto_bands: tuple[ComportoBand, ...] = ()
    comporto_by_equity: bool = False
    comporto_per_illness: bool = False
    window_alternative: tuple[ComportoWindow, ...] = ()
    last_period_minimum: LastPeriodMinimum | None = None
    carenza_by_event: CarenzaByEvent | None = None
    carenza_min_days: int | None = Field(default=None, ge=1)
    carenza_first_day_min_days: int | None = Field(default=None, ge=1)
    max_duration_days: int = Field(default=180, ge=1)
    cumulation: SicknessCumulation | None = None
    net_basis: bool = False
    apprentices_excluded: bool = False
    hospital_employer_share: Decimal | None = Field(default=None, gt=0, le=1)
    after_probation: bool = False
    permanent_only: bool = False
    employer_share: Decimal | None = Field(default=None, ge=0, le=1)
    hourly_employer_integration: HourlyEmployerIntegration | None = None
    annual_daily_share: Decimal | None = Field(default=None, ge=0, le=1)
    daily_share_min_days: int | None = Field(default=None, ge=1)
    daily_share_annual_max_days: int | None = Field(default=None, ge=1)
    daily_share_reference_month: int | None = Field(default=None, ge=1, le=12)
    fixed_term_daily_share: FixedTermDailyShare | None = None
    inps_regime: str | None = None
    daily_divisor_method: DailyDivisorMethod | None = None
    holiday: SicknessHoliday | None = None
    short_absence_deductions: ShortSicknessDeductions | None = None
    provenance: RuleProvenance | None = None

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
        check_windows(self.comporto_windows)
        check_windows(self.comporto_bands)
        check_windows(self.window_alternative)
        per_episode = (
            self.tiers
            or self.day_bands
            or self.comporto_calendar_year
            or self.comporto_windows
            or self.comporto_bands
            or self.carenza_by_event is not None
            or "max_duration_days" in self.model_fields_set
        )
        if self.cumulation is not None and per_episode:
            msg = (
                "sickness rules with a cumulation count the tier and the "
                "comporto over it: drop tiers and max_duration_days"
            )
            raise ValueError(msg)
        return self
