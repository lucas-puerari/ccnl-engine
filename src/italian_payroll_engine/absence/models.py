"""Absence rule models for CCNL contracts."""

from __future__ import annotations

from decimal import Decimal
from enum import StrEnum
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.absence.paid.models import AbsenceReason
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


class DailyDivisorMethod(StrEnum):
    """How the daily rate is derived for absence deductions.

    * ``by_25``: ``gross_monthly / 25`` per Monday to Saturday (Attività
      minerarie, Vetro lampade e display): the days of ``by_26`` at a
      twenty-fifth, never more than one monthly pay.
    * ``by_22``: ``gross_monthly / 22`` — the quota of a CCNL with a
      five-day week (e.g. Logistica Art. 61 c. 3): one payable day is one
      Monday to Friday.
    * ``by_26``: ``gross_monthly / 26`` — the standard industria divisor.
    * ``by_30``: ``gross_monthly / 30`` — the PA calendar-month divisor.
    * ``by_hourly``: ``hourly_rate * daily_hours`` — for contracts that
      specify a daily working-hours figure.
    * ``by_month_hours``: ``gross_monthly * hours / working hours of the
      month`` — for contracts that deduct unworked hours in proportion to
      the working hours of the month (e.g. CCNL Concia art. 51 b): one
      payable day is one Monday to Friday, weekday holidays included, so
      the divisor is the Mondays to Fridays of the month.
    """

    BY_22 = "by_22"
    BY_25 = "by_25"
    BY_26 = "by_26"
    BY_30 = "by_30"
    BY_HOURLY = "by_hourly"
    BY_MONTH_HOURS = "by_month_hours"


class WeekDaysMethod(BaseModel):
    """The daily divisor of a full-time week of other days than the default.

    Pulizia artigianato art. 34: "dividendo la retribuzione mensile per 22
    nel caso di settimana corta e per 26 nel caso di prestazione su sei
    giorni settimanali"; it applies when ``Employment.full_time_week_days``
    states ``days``.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    days: int = Field(ge=5, le=6)
    method: DailyDivisorMethod
    provenance: RuleProvenance


class HoursMethod(StrEnum):
    """What an absence of hours (a late arrival, a short leave) deducts.

    * ``up_to_day``: each hour at the hourly quota, the hours of one date never
      more than the daily quota: the rule of a CCNL that states none.
    * ``each_hour``: each hour at the hourly quota, whatever the day costs, for
      a clause that prices the hours lost (Cooperative sociali art. 41).
    """

    UP_TO_DAY = "up_to_day"
    EACH_HOUR = "each_hour"


class AbsentHours(BaseModel):
    """The clause read on an absence of hours, or on the hour of the month.

    ``each_hour_reasons`` are the reasons whose own clause prices each hour, in
    a CCNL whose other hours stop at the day (Comparto Sanità art. 57 c. 1: a
    strike, "la trattenuta per ogni ora").
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    method: HoursMethod = HoursMethod.UP_TO_DAY
    each_hour_reasons: tuple[str, ...] = ()
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _reasons_of_a_day(self) -> Self:
        if self.each_hour_reasons and self.method is not HoursMethod.UP_TO_DAY:
            msg = "each_hour_reasons need the up_to_day method"
            raise ValueError(msg)
        return self

    def each_hour(self, reason: str | None) -> bool:
        """Whether each hour of an absence for ``reason`` has its price.

        Returns:
            False when the hours of a date stop at its daily quota.
        """
        return self.method is HoursMethod.EACH_HOUR or reason in self.each_hour_reasons


class UnpaidDayMethod(StrEnum):
    """The basis used to withhold pay for a whole working day."""

    HOURS = "hours"
    MONTH_HOURS = "month_hours"
    WEEK_HOURS = "week_hours"
    FIXED_DAYS = "fixed_days"
    ANNUAL_WEEK_DAYS = "annual_week_days"


class UnpaidDay(BaseModel):
    """A deduction clause independent of the insured comparison quota.

    ``divisor`` is the contractual divisor for hours, week hours, and fixed
    days; for month hours it divides ``multiplier`` (a coefficient of one
    by default). For annual pay ``multiplier`` is the share of a twelfth.
    ``reason`` restricts a clause to that reason; otherwise it covers any
    unpaid working day. ``required_role`` selects a cohort by a stated role;
    ``excluded_roles`` limits a clause to workers with known roles outside
    that list. ``base_excluded`` can select the monthly pay
    elements instead of taking the existing absence base.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    method: UnpaidDayMethod
    provenance: RuleProvenance
    divisor: Decimal = Field(default=Decimal(1), gt=0)
    multiplier: Decimal = Field(default=Decimal(1), gt=0)
    reason: str | None = None
    required_role: str | None = None
    excluded_roles: tuple[str, ...] = ()
    base_excluded: tuple[str, ...] | None = None


#: Days of the week whose hours ``by_month_hours`` counts.
_WEEK_DAYS = 5


class AbsenceRules(BaseModel):
    """Layer 3 rules for unpaid-absence (assenza non retribuita) deductions.

    ``daily_divisor_method`` controls how the daily rate is computed:

    * ``by_25``: ``gross_monthly / 25`` per Monday to Saturday.
    * ``by_22``: ``gross_monthly / 22`` per Monday to Friday.
    * ``by_26``: ``gross_monthly / 26`` (standard industria divisore).
    * ``by_30``: ``gross_monthly / 30`` (PA calendar-month convention).
    * ``by_hourly``: ``hourly_rate * daily_hours`` — ``daily_hours`` must
      be provided.
    * ``by_month_hours``: ``gross_monthly / Mondays to Fridays of the month``
      per Monday to Friday.

    ``daily_hours`` also gives ``by_month_hours`` the hours of a full day, to
    count the hours of the month an absence of hours is divided by;
    ``provenance`` links this rule to its source CCNL article;
    ``declared_reading`` opts a derived ``by_30`` rule into pricing whole
    unpaid days where the agreement does not state the daily quota;
    ``declared_day_provenance`` cites a separate thirtieth for whole unpaid
    days without changing the general daily rule;
    ``week_days_methods`` the methods of a stated full-time week;
    ``weekly_daily_quota`` measures a day as the hourly quota times the
    dated contractual weekly hours divided by the working days of the week;
    ``half_month_categories`` the worker categories whose partly employed
    month of at least half its payable days is paid the monthly pay less
    the quotas of the days not covered (Attività minerarie operai art. 9
    c. 5), the others being paid the quotas of the days covered;
    ``reasons`` the absences the CCNL names, paid in part or out of the
    seniority;
    ``hours`` the clause read on an absence of hours, deducted at the hourly
    quota of the hourly base (Commercio arts. 215 and 240: "le spettanze
    corrispondenti al ritardo"); ``None`` when none was read;
    ``quota_per_absent_day`` whether a clause withholds one daily quota for
    each day of absence in any month (Turismo art. 150 c. 2): a month with
    a day to pay keeps one quota (:mod:`italian_payroll_engine.absence.month.rules`);
    ``part_month_less_hours`` whether, under ``by_hourly``, a month the
    employment covers in part is paid the monthly pay less the hours not
    worked, as an unpaid absence of the same days (Chimica art. 16 point 1 b:
    "Ai lavoratori che abbiano prestato la loro opera per un periodo
    inferiore ad un mese [...] verrà detratta la retribuzione afferente le
    ore non lavorate"), in place of the hours worked;
    ``part_month_thirtieths`` the clause under which, with ``by_hourly``, a
    month the employment covers in part is paid by thirtieths, one a
    calendar day, because the daily quota of the CCNL is a share of the days of the year
    (ABI art. 114 c. 15: "1/360 della retribuzione annua per ogni
    giornata"), while an unpaid absence keeps the hourly quota;
    ``unpaid_day`` independently prices whole working days of unpaid absence
    when verified; insured and partial-month pay continue to use this rule's
    existing fields;
    ``base_excluded`` the pay an absence divides, when its clause names other
    elements than the overtime hour (Alimentari art. 51: "la retribuzione
    mensile"): every monthly element but the allowances listed, ``None`` for
    the hourly base of the CCNL;
    ``base_excluded_provenance`` the source of that choice, when the one of
    ``provenance`` does not cover it: a rule read again only on its base keeps
    the record of its first reading;
    ``service_prorated_allowances`` monthly allowances that the absence quota
    also deducts under their own service clause, even outside the hourly
    basis. A whole unpaid month loses their full employed-month amount.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    daily_divisor_method: DailyDivisorMethod = DailyDivisorMethod.BY_26
    daily_hours: Decimal | None = None
    provenance: RuleProvenance | None = None
    week_days_methods: tuple[WeekDaysMethod, ...] = ()
    weekly_daily_quota: bool = False
    half_month_categories: tuple[WorkerCategory, ...] = ()
    reasons: tuple[AbsenceReason, ...] = ()
    hours: AbsentHours | None = None
    quota_per_absent_day: bool = False
    part_month_less_hours: bool = False
    part_month_thirtieths: RuleProvenance | None = None
    base_excluded: tuple[str, ...] | None = None
    base_excluded_provenance: RuleProvenance | None = None
    service_prorated_allowances: tuple[str, ...] = ()
    unpaid_day: tuple[UnpaidDay, ...] = ()
    declared_reading: bool = False
    declared_day_provenance: RuleProvenance | None = None
    hospital_suspends_vacation: RuleProvenance | None = None

    @model_validator(mode="after")
    def _sourced_base(self) -> Self:
        if self.base_excluded_provenance is not None and self.base_excluded is None:
            msg = "base_excluded_provenance needs base_excluded"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _part_month_by_the_hour(self) -> Self:
        by_hour = self.daily_divisor_method is DailyDivisorMethod.BY_HOURLY
        if self.part_month_less_hours and not by_hour:
            msg = "part_month_less_hours needs the by_hourly method"
            raise ValueError(msg)
        if self.part_month_thirtieths is not None and (
            self.part_month_less_hours or not by_hour
        ):
            msg = (
                "part_month_thirtieths needs the by_hourly method "
                "and excludes part_month_less_hours"
            )
            raise ValueError(msg)
        return self

    def hours_of_day(
        self, week: Decimal | None, week_days: int | None
    ) -> Decimal | None:
        """Return the hours of a full-time day, Monday to Friday.

        Args:
            week: Full-time weekly hours, when stated.
            week_days: Days of the full-time week, when stated.

        Returns:
            A fifth of ``week``, or ``daily_hours`` when it is not stated;
            ``None`` without both, or for a week of other than five days.
        """
        if week_days not in {None, _WEEK_DAYS}:
            return None
        return self.daily_hours if week is None else week / _WEEK_DAYS
