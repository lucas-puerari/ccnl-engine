"""Working-time and leave rule models for CCNL contracts."""

import itertools
from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.working_time.hourly.models import (
    HourlyBaseElements,
    HourlyVariants,
)
from italian_payroll_engine.working_time.overlap import rules as overlap
from italian_payroll_engine.working_time.overtime.assignment.rules import (
    AssignmentAbsorption,
)
from italian_payroll_engine.working_time.overtime.day.rules import DailyCount
from italian_payroll_engine.working_time.overtime.elastic.models import ElasticAllowance
from italian_payroll_engine.working_time.overtime.limit.models import AnnualLimits
from italian_payroll_engine.working_time.overtime.multiweek.rules import MultiweekExcess
from italian_payroll_engine.working_time.overtime.quota.rules import OvertimeExemptQuota
from italian_payroll_engine.working_time.overtime.supplementary.rules import (
    SupplementaryExcess,
)
from italian_payroll_engine.working_time.supplement.models import (
    HourlyBaseMethod,
    IndividualElementsRule,
    SupplementBand,
)
from italian_payroll_engine.working_time.tfr.models import SupplementTfr
from italian_payroll_engine.working_time.week.default.models import DefaultWeek
from italian_payroll_engine.working_time.week.divisor.rules import (
    WeekDivisor,
    overlapping,
)
from italian_payroll_engine.working_time.week.normal.models import NormalWeek
from italian_payroll_engine.working_time.week.role.models import RoleWeek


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
    with the other hours.  ``REST_DAY`` and ``NIGHT_SUNDAY`` need a band of their own.
    """

    WEEKDAY = "weekday"
    NIGHT = "night"
    HOLIDAY = "holiday"
    HOLIDAY_COMPENSATORY_REST = "holiday_compensatory_rest"
    REST_DAY = "rest_day"
    NIGHT_HOLIDAY = "night_holiday"
    NIGHT_HOLIDAY_COMPENSATORY_REST = "night_holiday_compensatory_rest"
    NIGHT_SUNDAY = "night_sunday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"
    SUPPLEMENTARE = "supplementare"
    SUPPLEMENTARE_NOTTURNO = "supplementare_notturno"
    ELASTICA_COLLOCAZIONE = "elastica_collocazione"
    ELASTICA_COLLOCAZIONE_BREVE_PREAVVISO = "elastica_collocazione_breve_preavviso"
    ELASTICA_AUMENTO = "elastica_aumento"
    ELASTICA_AUMENTO_BREVE_PREAVVISO = "elastica_aumento_breve_preavviso"
    PLURISETTIMANALE = "plurisettimanale"
    PLURISETTIMANALE_SABATO = "plurisettimanale_sabato"
    PLURISETTIMANALE_IMPROVVISO = "plurisettimanale_improvviso"
    PLURISETTIMANALE_IMPROVVISO_SABATO = "plurisettimanale_improvviso_sabato"
    ORE_SPOSTATE = "ore_spostate"
    CORSO_RECUPERO = "corso_recupero"
    INSEGNAMENTO_AGGIUNTIVO = "insegnamento_aggiuntivo"
    NON_INSEGNAMENTO_AGGIUNTIVO = "non_insegnamento_aggiuntivo"
    ASSEMBLEA = "assemblea"
    FORMAZIONE = "formazione"
    RECUPERO_RIPOSO_GIORNALIERO_TARDIVO = "recupero_riposo_giornaliero_tardivo"


class OvertimeBand(BaseModel):
    """One overtime/supplement band: a rate applied to a specific work kind.

    ``kind`` controls how ``rate`` is interpreted:

    * ``percentage``: supplement = rate * full-time hourly base * hours.
    * ``indennita_per_hour``, ``indennita_per_shift``: fixed EUR each.

    ``applies_to_kinds``: its work kinds; ``hour_threshold_per_day``/``_week``/``_year``
    keep it to the hours beyond; ``daily_count``, ``weekly_count``: which hours count.
    ``required_context_kinds``: applied only when ALL have declared hours.
    ``levels``, ``subsectors`` and ``categories`` restrict it when non-empty.
    ``premium_base``: the monthly elements of the percentage premium, when not
    those of the ordinary hour; ``hour_base``: those of the hour itself (Cooperative
    agricole art. 48); ``base_excluded``: what the hour and its premium leave out, in
    place of ``hourly_base_excluded`` (Edilizia artigianato art. 97: the cash is in).
    ``rateo_base_excluded`` leaves elements out only when accruing extra payments.
    ``shift_workers`` keeps an overtime band to the turnisti
    (``OvertimeEvent.in_periodic_shift``) if ``True``, to the others if ``False``, to
    all if ``None`` (Federmeccanica art. 7); ``after_night_shift`` to that after a night
    shift of so many hours; ``role``, to an ``Employment.roles`` code, replacing the
    general band; ``occasional`` alike (not ``OvertimeEvent.non_occasional``).
    ``hour_paid`` false pays the premium alone (Commercio art. 149, quadri);
    ``multiweek_hour_paid`` pays the hour too of a kind otherwise in the pay of the
    schedule (Mobilità Area AF art. 28.3.2: the hours beyond those of the month).
    ``premium_on_actual_pay``: the individual elements count in the premium of an
    ``hour_only`` CCNL too (Commercio art. 96). ``exception``: a case the clause leaves
    out and no event states (notice). ``tfr``: in the TFR base, over the CCNL's rule.
    ``sunday_rate``: the rate of a date that is a Sunday (Chimica art. 3 D 17).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    code: str
    description: str
    kind: TimeSupplementKind
    rate: TimeSeries
    sunday_rate: Decimal | None = Field(default=None, ge=0, le=2)
    hour_threshold_per_day: int | None = None
    daily_count: DailyCount = DailyCount.OVERTIME
    hour_threshold_per_week: Decimal | None = None
    weekly_count: DailyCount = DailyCount.WORKED
    hour_threshold_per_year: Decimal | None = None
    applies_to_kinds: tuple[WorkKind, ...]
    required_context_kinds: tuple[WorkKind, ...] = ()
    levels: tuple[str, ...] = ()
    subsectors: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    role: str | None = None
    certified_role_only: bool = False
    premium_base: HourlyBaseMethod | None = None
    hour_base: HourlyBaseMethod | None = None
    base_excluded: tuple[str, ...] | None = None
    rateo_base_excluded: tuple[str, ...] = ()
    shift_workers: bool | None = None
    after_night_shift: Decimal | None = Field(default=None, gt=Decimal(0))
    occasional: bool | None = None
    hour_paid: bool = True
    multiweek_hour_paid: bool = False
    premium_on_actual_pay: bool = False
    exception: str | None = None
    tfr: SupplementTfr | None = None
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
    (:class:`HourlyBaseMethod`), derived only when ``hourly_base_provenance`` is
    verified; otherwise the caller states it.  ``hourly_divisor_weekly_hours``, when
    set, is the full-time week of the divisor: another is not derived, unless
    ``week_divisors`` holds its divisor or ``role_week`` covers it; unset, it holds
    for every week but those, ``normal_week`` being the contractual one and
    ``default_week`` the one of a worker whose hours are not stated.
    ``individual_elements`` says whether the worker's individual elements
    enter the base (:class:`IndividualElementsRule`).
    ``hourly_base_excluded``, the allowances a ``gross_incl_allowances`` base
    leaves out (Logistica art. 74; ``seniority``: Edilizia artigianato art. 57);
    ``hourly_base_allowances`` is a closed list of non-individual allowance
    codes for the default quota, in addition to the salary and seniority
    selected by the method; ``None`` uses the method's ordinary selection.
    ``hourly_base_elements`` rules others (:class:`HourlyBaseElements`).
    ``holiday_rest_settlement`` sources payment of declared holiday hours left
    without compensatory rest at the deadline, at the ordinary hourly quota.
    ``hourly_base_yearly_payments`` adds to the overtime hour, and to a band that
    says so, the rateo of the further payments (Sanità art. 47 c. 7);
    ``hourly_variants``: shifts, part-time staff.
    ``overtime_bank_share`` is the fraction of the ordinary overtime premium
    paid at once when the worker elects rest, not the value of the deferred
    hours; its provenance is the bank clause; a share of 0 pays nothing.
    With ``overtime_bank_seasonal_only`` only a seasonal worker of a seasonal
    business banks, whose term extended by the rest counts ratei and ferie in
    26ths (``rest_extension_26ths``, FIPE art. 127).
    ``overtime_bands`` lists the :class:`OvertimeBand` entries, which all
    accumulate; ``long_week_overtime_bands`` replace those sharing a kind and
    category for a week with a ``pay_share`` (Laterizi art. 68), ``role_overtime_bands``
    for a role; ``supplement_bands`` are those of ordinary night, holiday, shift work.
    ``overtime_exempt_quota`` is the extra premium of the overtime past the
    yearly 'quote esenti' (:class:`OvertimeExemptQuota`);
    ``supplementary_excess`` the rate of the part-time supplementary hours
    past a share of the agreed time (:class:`SupplementaryExcess`);
    ``multiweek_excess`` the points added to the multi-week premiums past some hours,
    ``annual_limits`` those of the year; ``elastic_allowance`` what replaces them.
    ``overtime_assignment_absorption`` uses a certified recurring assignment value.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    hourly_base_method: HourlyBaseMethod = HourlyBaseMethod.MINIMO_TABELLARE
    hourly_base_provenance: RuleProvenance | None = None
    hourly_divisor_weekly_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    week_divisors: tuple[WeekDivisor, ...] = Field(default=())
    normal_week: NormalWeek | None = None
    default_week: DefaultWeek | None = None
    role_week: RoleWeek | None = None
    role_weeks: tuple[RoleWeek, ...] = Field(default=())
    individual_elements: IndividualElementsRule | None = None
    hourly_base_excluded: tuple[str, ...] = Field(default=())
    hourly_base_allowances: tuple[str, ...] | None = None
    holiday_rest_settlement: RuleProvenance | None = None
    hourly_base_elements: HourlyBaseElements = HourlyBaseElements()
    hourly_base_yearly_payments: int | None = Field(default=None, ge=13, le=16)
    hourly_variants: HourlyVariants | None = None
    overtime_bands: tuple[OvertimeBand, ...] = Field(default=())
    long_week_overtime_bands: tuple[OvertimeBand, ...] = Field(default=())
    role_overtime_bands: tuple[OvertimeBand, ...] = Field(default=())
    overtime_assignment_absorption: AssignmentAbsorption | None = None
    overtime_bank_share: Decimal | None = Field(default=None, ge=0, le=1)
    overtime_bank_fixed_premium: Decimal | None = Field(default=None, ge=0)
    overtime_flex_hours: Decimal | None = Field(default=None, gt=0)
    overtime_cash_after_hours: Decimal | None = Field(default=None, gt=0)
    overtime_bank_provenance: RuleProvenance | None = None
    overtime_bank_seasonal_only: bool = False
    rest_extension_26ths: RuleProvenance | None = None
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
            ValueError: When ``week_divisors`` names a week twice for the same
                worker, or ``hourly_divisor_weekly_hours``.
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
            ValueError: When two bands of one work, role and service share one.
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
