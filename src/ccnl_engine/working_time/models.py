"""Working-time and leave rule models for CCNL contracts."""

import itertools
from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from ccnl_engine.agreement.validity.rules import TimeSeries
from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.working_time.overlap import rules as overlap
from ccnl_engine.working_time.overtime.day.rules import DailyCount
from ccnl_engine.working_time.overtime.elastic.models import ElasticAllowance
from ccnl_engine.working_time.overtime.limit.models import AnnualLimits
from ccnl_engine.working_time.overtime.multiweek import MultiweekExcess
from ccnl_engine.working_time.overtime.quota import OvertimeExemptQuota
from ccnl_engine.working_time.overtime.supplementary import SupplementaryExcess
from ccnl_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualElementsRule,
    SupplementBand,
)
from ccnl_engine.working_time.week.divisor import WeekDivisor, overlapping


class TimeSupplementKind(StrEnum):
    """How the overtime band rate is applied."""

    PERCENTAGE = "percentage"
    INDENNITA_PER_SHIFT = "indennita_per_shift"
    INDENNITA_PER_HOUR = "indennita_per_hour"


class WorkKind(StrEnum):
    """Kind of working time for overtime band matching.

    ``NIGHT_HOLIDAY`` represents hours worked at night *on* a public holiday
    (lavoro straordinario festivo-notturno).  The caller must declare these
    hours separately in :attr:`OvertimeHours.night_holiday_hours`; they do not overlap
    with ``night_hours`` or ``holiday_hours``.  ``REST_DAY`` and ``NIGHT_SUNDAY`` are
    paid apart where the CCNL has a band for them.
    """

    WEEKDAY = "weekday"
    NIGHT = "night"
    HOLIDAY = "holiday"
    REST_DAY = "rest_day"
    NIGHT_HOLIDAY = "night_holiday"
    NIGHT_SUNDAY = "night_sunday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"
    SUPPLEMENTARE = "supplementare"
    ELASTICA_COLLOCAZIONE = "elastica_collocazione"
    ELASTICA_AUMENTO = "elastica_aumento"
    PLURISETTIMANALE = "plurisettimanale"
    PLURISETTIMANALE_SABATO = "plurisettimanale_sabato"
    PLURISETTIMANALE_IMPROVVISO = "plurisettimanale_improvviso"
    PLURISETTIMANALE_IMPROVVISO_SABATO = "plurisettimanale_improvviso_sabato"
    CORSO_RECUPERO = "corso_recupero"
    INSEGNAMENTO_AGGIUNTIVO = "insegnamento_aggiuntivo"
    NON_INSEGNAMENTO_AGGIUNTIVO = "non_insegnamento_aggiuntivo"


class OvertimeBand(BaseModel):
    """One overtime/supplement band: a rate applied to a specific work kind.

    ``kind`` controls how ``rate`` is interpreted:

    * ``percentage``: supplement = rate * full-time hourly base * hours.
    * ``indennita_per_hour``: supplement = rate * hours (fixed EUR/hour).
    * ``indennita_per_shift``: supplement = rate * shift count (fixed EUR/shift).

    ``applies_to_kinds`` lists its work kinds; ``hour_threshold_per_day`` /
    ``_week`` / ``_year`` (overtime of the year) keep it to the hours beyond;
    ``daily_count`` says which hours of the day (:class:`DailyCount`) count.
    ``required_context_kinds``, when non-empty, makes this a conditional band:
    it is only applied when ALL listed kinds also have non-zero declared hours.
    ``levels``, when non-empty, restricts the band to those level codes (a
    PA table of hourly amounts by area); empty, it applies to every level.
    ``subsectors`` (``EmployerProfile.subsector``) and ``categories`` restrict
    it alike (Alimentari art. 31: tables by industry and category).
    ``premium_base`` selects the monthly elements for the percentage premium
    when they differ from those used to pay the ordinary hour; ``hour_base``
    those of the hour itself in place of the CCNL method (Cooperative
    agricole art. 48: the impiegati on minimo, integrativo and seniority).
    ``shift_workers`` keeps an overtime band to the turnisti
    (``OvertimeEvent.in_periodic_shift``) when ``True``, to the others when
    ``False`` (Federmeccanica art. 7: a column for each); ``None``, to all;
    ``after_night_shift`` to that following a night shift of so many hours;
    ``role``, to an ``Employment.roles`` code, replacing the general band;
    ``occasional`` to occasional overtime (``OvertimeEvent.non_occasional``
    false) when ``True``, to the other when ``False``, to all when ``None``.
    ``hour_paid`` false pays the premium alone (Commercio art. 149, quadri).
    ``exception``: a case the clause leaves out and no event states (notice).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    kind: TimeSupplementKind
    rate: TimeSeries
    hour_threshold_per_day: int | None = None
    daily_count: DailyCount = DailyCount.OVERTIME
    hour_threshold_per_week: Decimal | None = None
    hour_threshold_per_year: Decimal | None = None
    applies_to_kinds: tuple[WorkKind, ...]
    required_context_kinds: tuple[WorkKind, ...] = ()
    levels: tuple[str, ...] = ()
    subsectors: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    role: str | None = None
    premium_base: HourlyBaseMethod | None = None
    hour_base: HourlyBaseMethod | None = None
    shift_workers: bool | None = None
    after_night_shift: Decimal | None = Field(default=None, gt=Decimal(0))
    occasional: bool | None = None
    hour_paid: bool = True
    exception: str | None = None
    provenance: RuleProvenance | None = None


def _unconditional_keys(band: OvertimeBand) -> list[str]:
    """Return the work kind and shift column keys an unpredicated band takes.

    Returns:
        ``kind/column/role`` for each kind and column (both columns without
        ``shift_workers``); none for a band with a threshold or a context.
    """
    context = band.required_context_kinds or band.after_night_shift
    if context or _has_threshold(band):
        return []
    shift = band.shift_workers
    columns = (True, False) if shift is None else (shift,)
    kinds = itertools.product(band.applies_to_kinds, columns)
    return [f"{k}/{c}/{band.role}" for k, c in kinds]


def _has_threshold(band: OvertimeBand) -> bool:
    thresholds = (band.hour_threshold_per_week, band.hour_threshold_per_year)
    return (*thresholds, band.hour_threshold_per_day) != (None, None, None)


class TimeSupplements(BaseModel):
    """Layer 3 time-supplement rules (overtime, night work, holiday work).

    ``hourly_base_method`` names the monthly pay elements divided by
    ``parameters.hourly_divisor`` for the hourly rate of the CCNL
    (:class:`HourlyBaseMethod`).  The engine derives an hourly rate from it
    only when ``hourly_base_provenance`` is verified; otherwise the caller
    states the rate.  ``hourly_divisor_weekly_hours``, when set, is the
    full-time week of the divisor: another full-time week is not derived,
    unless ``week_divisors`` holds its divisor; unset, the divisor holds for
    every week but those (Grafica: 156 on the night-shift week).
    ``individual_elements`` says whether the worker's individual elements
    enter the base (:class:`IndividualElementsRule`).
    ``hourly_minimum_by_level`` holds direct hourly floors selected from a
    sub-sector's own table, rather than a monthly minimum divided by 169.
    ``hourly_base_excluded`` names the allowances a ``gross_incl_allowances``
    base leaves out (Logistica art. 74: EDR 2021 "nessuna incidenza su alcun
    istituto contrattuale"; ``seniority``: Edilizia artigianato art. 57).
    ``hourly_base_yearly_payments`` adds to the base of the overtime hour
    the rateo of the further monthly payments, the monthly elements times
    the payments over 12 (Sanità art. 47 c. 7); the maggiorazioni of night,
    holiday and shift work stay on the monthly elements.
    ``overtime_bank_share`` is the fraction of the ordinary overtime premium
    paid immediately when the worker elects rest instead of payment; it does
    not value the deferred base hours or track a rest balance. Its provenance
    identifies the bank clause, apart from the band; a share of 0 pays nothing
    (Turismo art. 114 bis c. 5).  With ``overtime_bank_fixed_term_only``
    only a fixed-term worker banks, with ``overtime_bank_seasonal_only`` only
    a seasonal worker of a seasonal business, whose term extended by the rest
    counts ratei and ferie in 26ths (``rest_extension_26ths``, FIPE art. 127);
    ``rest_extension_ratei_only``: for those ratei alone.
    ``overtime_bands`` lists the :class:`OvertimeBand` entries, which all
    accumulate; ``long_week_overtime_bands`` replace those sharing a kind and
    category for a week with a ``pay_share`` (Laterizi art. 68: 27%, 30%);
    ``supplement_bands`` are those of ordinary night, holiday, shift work.
    ``overtime_exempt_quota`` is the extra premium of the overtime past the
    yearly 'quote esenti' (:class:`OvertimeExemptQuota`);
    ``supplementary_excess`` the rate of the part-time supplementary hours
    past a share of the agreed annual hours (:class:`SupplementaryExcess`);
    ``multiweek_excess`` the points added to the multi-week premiums past a
    threshold of hours (:class:`MultiweekExcess`); ``annual_limits`` the
    yearly limits of the overtime and elastic hours (:class:`AnnualLimits`);
    ``elastic_allowance`` the allowance agreed in place of clause premiums.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hourly_base_method: HourlyBaseMethod = HourlyBaseMethod.MINIMO_TABELLARE
    hourly_base_provenance: RuleProvenance | None = None
    hourly_minimum_by_level: dict[str, TimeSeries] = Field(default_factory=dict)
    hourly_divisor_weekly_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    week_divisors: tuple[WeekDivisor, ...] = Field(default=())
    individual_elements: IndividualElementsRule | None = None
    hourly_base_excluded: tuple[str, ...] = Field(default=())
    hourly_base_yearly_payments: int | None = Field(default=None, ge=13, le=16)
    overtime_bands: tuple[OvertimeBand, ...] = Field(default=())
    long_week_overtime_bands: tuple[OvertimeBand, ...] = Field(default=())
    overtime_bank_share: Decimal | None = Field(
        default=None, ge=Decimal(0), le=Decimal(1)
    )
    overtime_bank_provenance: RuleProvenance | None = None
    overtime_bank_fixed_term_only: bool = False
    overtime_bank_seasonal_only: bool = False
    rest_extension_26ths: RuleProvenance | None = None
    rest_extension_ratei_only: RuleProvenance | None = None
    supplement_bands: tuple[SupplementBand, ...] = Field(default=())
    overtime_exempt_quota: OvertimeExemptQuota | None = None
    supplementary_excess: SupplementaryExcess | None = None
    multiweek_excess: MultiweekExcess | None = None
    annual_limits: AnnualLimits | None = None
    elastic_allowance: ElasticAllowance | None = None

    @model_validator(mode="after")
    def _distinct_weeks(self) -> Self:
        """Reject a week divisor of the week of the CCNL divisor, or twice.

        Returns:
            The validated instance.

        Raises:
            ValueError: When ``week_divisors`` names
                ``hourly_divisor_weekly_hours`` or a week twice for the same
                worker.
        """
        weeks = [w.weekly_hours for w in self.week_divisors]
        if not weeks:
            return self
        own = self.hourly_divisor_weekly_hours
        if own in weeks or overlapping(self.week_divisors):
            msg = (
                "week_divisors name each week other than "
                f"hourly_divisor_weekly_hours once: {own} and {weeks}"
            )
            raise ValueError(msg)
        return self

    @field_validator("overtime_bands")
    @classmethod
    def _no_ambiguous_collisions(
        cls, bands: tuple[OvertimeBand, ...]
    ) -> tuple[OvertimeBand, ...]:
        """Reject overlapping bands with no threshold or context predicate.

        Two or more bands for the same WorkKind are only allowed when an hour
        threshold, ``required_context_kinds`` or the shift column
        (``shift_workers``) tells them apart.

        Returns:
            The validated bands tuple unchanged.

        Raises:
            ValueError: If two or more unconditional bands share a WorkKind.
        """
        unconditional: dict[str, list[OvertimeBand]] = {}
        for band in bands:
            for key in _unconditional_keys(band):
                unconditional.setdefault(key, []).append(band)
        collisions = {
            k.split("/")[0]: [b.code for b in found]
            for k, found in unconditional.items()
            if overlap.bands_overlap(found, overlap.overtime_terms)
        }
        if collisions:
            msg = "Ambiguous OvertimeBand collisions (missing threshold or predicate): "
            msg += "; ".join(f"{k}: {c}" for k, c in sorted(collisions.items()))
            raise ValueError(msg)
        return bands

    @field_validator("supplement_bands")
    @classmethod
    def _one_band_per_work(
        cls, bands: tuple[SupplementBand, ...]
    ) -> tuple[SupplementBand, ...]:
        """Reject two bands of the same work, role, service and kind for a level.

        Returns:
            The validated bands unchanged.

        Raises:
            ValueError: When two bands of one work, role and service share
                a level.
        """
        groups: dict[tuple[object, ...], list[SupplementBand]] = {}
        for band in bands:
            key = (band.work, band.role, band.service, band.added)
            groups.setdefault(key, []).append(band)
        clashes = [
            f"{work}/{role}: {[b.code for b in found]}"
            for (work, role, *_), found in groups.items()
            if overlap.bands_overlap(found, overlap.supplement_terms)
        ]
        if clashes:
            msg = "Ambiguous SupplementBand collisions: " + "; ".join(sorted(clashes))
            raise ValueError(msg)
        return bands
