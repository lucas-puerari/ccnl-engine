"""Sickness rule models for CCNL contracts."""

import itertools
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.absence.models import DailyDivisorMethod
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.sickness.comporto.chain import ChainComporto
from ccnl_engine.sickness.comporto.disability import DisabilityExtension
from ccnl_engine.sickness.comporto.minimum import LastPeriodMinimum
from ccnl_engine.sickness.comporto.models import (
    ComportoBand,
    ComportoWindow,
    HospitalComportoRule,
    check_windows,
)
from ccnl_engine.sickness.comporto.prolonged import ProlongedComporto
from ccnl_engine.sickness.cumulation.exclusions import CountExclusions
from ccnl_engine.sickness.cumulation.pay_count import PayCountRules
from ccnl_engine.sickness.diagnosis import SeriousIllnessKind
from ccnl_engine.sickness.holiday.models import SicknessHoliday
from ccnl_engine.sickness.integration.band.models import (
    SicknessDayBand,
    SicknessSeniorityBand,
    SicknessTermBand,
)
from ccnl_engine.sickness.integration.condition.models import (
    CarenzaByEvent,
    HospitalStayRule,
    SeriousIllnessRule,
    ShortAbsenceReduction,
)
from ccnl_engine.sickness.integration.hourly import HourlyEmployerIntegration
from ccnl_engine.sickness.integration.share import FixedTermDailyShare
from ccnl_engine.sickness.integration.tier import SicknessTier
from ccnl_engine.sickness.short.models import ShortSicknessDeductions

_ONE = Decimal(1)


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
        convalescence_max_days: Days of the certified continuous
            convalescence after a hospital stay
            (``SicknessEpisode.convalescence``) left out of both counts with
            the stays, from the first day of each convalescence (Assaeroporti
            G34 point 6: 120); ``None`` leaves none out.
        disability_increase: Share by which the full-pay and comporto
            limits grow for an episode of an attested disability
            (``SeriousIllnessKind.ATTESTED_DISABILITY``; Assaeroporti G34
            point 10: 0.30), the days rounded up; ``None`` for none.
        excluded_from_counts: The other absences both counts leave out, if
            the CCNL says so (Esercizi cinematografici art. 64).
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
        working_days: Whether the counts are of working days, not of
            calendar days (Unionchimica art. 45: "giorni 215 lavorativi");
            the window stays of calendar days.
        pay_count: The days a pay count over the window (no
            ``reset_after_days``) leaves out or counts twice, if any.
        disability: The comporto a certified disability extends, if any.
        term_bands: The bands of a fixed-term or apprenticeship contract by
            its planned length (Chimica art. 40 B-C), in place of the
            seniority bands for a contract the shortest of them holds.
        disabled_comporto_increase: Share by which the comporto grows for a
            worker with a certified disability (the role
            ``certified_disability``; Chimica art. 31 B, renewal of 2025:
            "estesi di un ulteriore 30%"), the days rounded up; the pay is
            not extended.  ``None`` for none.
        therapy_cap_share: The therapy days (``excluded_treatment_days``)
            left out of the comporto at most, as a share of the comporto
            (Chimica art. 31 B: "fino ad un massimo di un periodo pari al
            100% del periodo di comporto spettante"); ``None`` for no cap.
        exhausted_restart_stay_days: A hospital stay longer than these days,
            in the episode that exhausted the treatment, starts it anew
            from its first day (Chimica art. 31 C, renewal of 2025:
            "ricomincia ex novo in caso di ricovero ospedaliero superiore a
            10 giorni"); ``None`` for no such rule.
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
    convalescence_max_days: int | None = Field(default=None, ge=1)
    disability_increase: Decimal | None = Field(default=None, gt=0, le=1)
    excluded_from_counts: CountExclusions | None = None
    hospital_restart_day: int | None = Field(default=None, ge=1)
    fixed_term_comporto_days: int | None = Field(default=None, ge=1)
    restart_after_full_pay_months: int | None = Field(default=None, ge=1)
    periodic_checks_outside_comporto: bool = False
    qualifying_kinds: frozenset[SeriousIllnessKind] = frozenset()
    comporto_over_chain: bool = False
    prolonged: ProlongedComporto | None = None
    chain_limits: ChainComporto | None = None
    working_days: bool = False
    pay_count: PayCountRules | None = None
    disability: DisabilityExtension | None = None
    term_bands: tuple[SicknessTermBand, ...] = ()
    disabled_comporto_increase: Decimal | None = Field(default=None, gt=0, le=1)
    therapy_cap_share: Decimal | None = Field(default=None, gt=0)
    exhausted_restart_stay_days: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _ordered_term_bands(self) -> Self:
        months = [b.term_months_until for b in self.term_bands]
        if months != sorted(set(months)):
            msg = f"term bands must increase in months; got {months}"
            raise ValueError(msg)
        return self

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
        integration_year_days: Sick days of the calendar year, every
            episode summed, the CCNL integrates; a later day of the year has
            no integration and no carenza, the comporto unchanged (Pulizia
            artigianato art. 44: "per la durata massima di 180 giorni
            nell'anno solare (1° gennaio - 31 dicembre)"); ``None`` for none.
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
        full_from_first_day_over: An illness longer than this many days pays
            every day in full, overriding the short-illness bands and carenza.
        full_from_first_day_until: Last day the retroactive full pay covers.
        disabled_comporto_days: Comporto for a certified disabled worker, for
            both the single illness and its rolling window.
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
    integration_year_days: int | None = Field(default=None, ge=1)
    comporto_windows: tuple[ComportoWindow, ...] = ()
    comporto_bands: tuple[ComportoBand, ...] = ()
    comporto_by_equity: bool = False
    comporto_per_illness: bool = False
    window_alternative: tuple[ComportoWindow, ...] = ()
    last_period_minimum: LastPeriodMinimum | None = None
    carenza_by_event: CarenzaByEvent | None = None
    full_from_first_day_over: int | None = Field(default=None, ge=1)
    full_from_first_day_until: int | None = Field(default=None, ge=1)
    disabled_comporto_days: int | None = Field(default=None, ge=1)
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
    short_absence_deductions: ShortSicknessDeductions | None = None
    provenance: RuleProvenance | None = None

    @property
    def counts_the_year(self) -> bool:
        """Whether a count of the rules starts on 1 January of the year."""
        return (
            self.comporto_calendar_year
            or self.integration_year_days is not None
            or self.carenza_by_event is not None
        )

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
            or self.integration_year_days is not None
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
