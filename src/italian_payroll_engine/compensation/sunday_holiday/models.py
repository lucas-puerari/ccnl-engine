"""The holidays a CCNL pays a further day for when they fall on a Sunday."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from italian_payroll_engine.absence.inputs import DISCIPLINARY_SUSPENSION
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance

__all__ = ["AddedHolidays", "ExHolidayPay", "SundayHolidayPay", "WeekDaysDivisor"]

_SUNDAY = 6
#: The festa nazionale, 25 April and 1 May (L. 260/1949 art. 5).
STATUTORY = frozenset({"04-25", "05-01", "06-02"})


class ExHolidayPay(BaseModel):
    """The pay of the ex holiday of 4 November in a month of the CCNL's own.

    Ceramica industria pays, "in occasione del pagamento della retribuzione
    del mese di agosto a fronte della ex festività del 4 novembre", 8/173 of
    the monthly pay, in place of the treatment of a holiday on a Sunday.

    Attributes:
        month: The month whose pay carries it.
        hours: The hours of hourly pay it is (Ceramica: 8).
        hourly_divisor: The divisor of the hourly pay (Ceramica: 173).
        provenance: The CCNL clause.
        part_year_reading: Evidence for retaining the full quota when the
            worker has August pay but less than a full year of service.
        requires_service_on_november_fourth: Whole quota only for employment
            on 4 November, with no annual proration.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    month: int = Field(ge=1, le=12)
    hours: Decimal = Field(gt=0)
    hourly_divisor: Decimal = Field(gt=0)
    provenance: RuleProvenance
    part_year_reading: RuleProvenance | None = None
    requires_service_on_november_fourth: bool = False


class WeekDaysDivisor(BaseModel):
    """The divisor of a clause's daily pay for a full-time week of ``days``."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    days: int = Field(ge=5, le=6)
    divisor: Decimal = Field(gt=0)


class AddedHolidays(BaseModel):
    """Holidays a later clause pays on a Sunday from a day on.

    Operai agricoli art. 41: from 1 January 2027 the festività
    infrasettimanali on a Sunday take the treatment of the national ones.

    Attributes:
        valid_from: First day the holidays are paid.
        holidays: The day codes added.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    valid_from: date
    holidays: tuple[str, ...] = Field(min_length=1)


class SundayHolidayPay(BaseModel):
    """The CCNL clause that pays a holiday falling on a Sunday.

    L. 260/1949 art. 5 pays the workers with a fixed salary a further daily
    quota for the civil holidays of 25 April, 1 May and 2 June falling on a
    Sunday; a CCNL extends it to other holidays.

    Attributes:
        holidays: The day codes of the national holiday calendar (``MM-DD``
            or ``easter_monday``) the CCNL pays on a Sunday; ``11-04`` for
            4 November, celebrated on the first Sunday of November (L.
            54/1977 art. 1 c. 2), paid with the same quota. An empty list
            explicitly grants no ordinary quota, including where the law's
            fallback is disapplied (L. 266/2005 art. 1 c. 224).
        divisor: The divisor of the daily pay the clause names (Chimica
            art. 16 point 2: 25); ``None`` for the CCNL absence divisor.
        excluded: The allowance codes the clause leaves out of the monthly
            pay (Concia art. 46 lett. g: the quadri function allowance).
        ex_november_fourth: The pay of 4 November in another month and
            share, in place of the quota of ``11-04``.
        on_rest_day: The clause pays the holidays falling on the worker's
            weekly rest day, whatever day it is (Turismo art. 127 c. 4: "A
            tutto il personale assente nelle giornate di festività per riposo
            settimanale [...] dovrà essere corrisposta una giornata di
            retribuzione"), and ``11-04`` on 4 November itself (art. 128 c.
            4); the statutory holidays on a Sunday stay paid by the law.
        rest_day_banked: A listed holiday on a weekly rest day other than
            Sunday gives a banked day of rest and no pay (:mod:`~.banked.rules`;
            UNEBA art. 54).  Not with ``on_rest_day``.
        sunday_banked: With ``rest_day_banked``, so does a listed holiday on a
            Sunday that ``sunday_paid`` leaves out (Mobilità Area AF art.
            29.2.4: "coincida con la domenica o con il diverso giorno").
        on_saturday: The clause also pays listed holidays falling on Saturday.
        on_coincident_holiday: The clause also pays a listed holiday falling
            on another national holiday, regardless of weekday.
        exclude_compensatory_rest_day: The clause with Saturday or coincident
            holiday pay excludes a non-Sunday weekly compensatory rest day.
        fourth_november_on_sunday: With ``on_rest_day``, ``11-04`` stays on
            the first Sunday of November, paid when it is the rest day
            (Pulizia artigianato art. 23: "il lavoratore beneficerà del
            trattamento previsto per le festività che coincidono con la
            domenica").
        annual_share: The share of a twelfth of the annual pay (the monthly
            pay times the CCNL's yearly payments) the divisor divides, for
            a daily pay so defined (BCC art. 114: "il 90,66% di un
            dodicesimo dell'ammontare annuo"); ``None`` for the monthly pay.
        week_days_divisors: The divisor of a full-time week of the days
            stated in ``Employment.full_time_week_days``, in place of
            ``divisor`` (BCC art. 114: 26 on a six-day week).
        added_from: Holidays paid only from a later day.
        hours: Hours of the hourly pay (the monthly pay over the CCNL hourly
            divisor) a holiday is paid instead of a daily quota (Tessile
            artigianato art. 111: "8 ore della retribuzione di fatto").
        week_hours_divisor: The divisor of the contractual week whose hours
            of the hourly pay a holiday is paid (Metalmeccanico artigianato:
            "1/6 dell'orario contrattuale", 6); the week is the one of the
            hourly divisor, 40 hours without one (D.Lgs. 66/2003 art. 3).
        ccnl_days: Days of the CCNL outside the national calendar it pays
            like its holidays (``MM-DD``, ``ascension`` or ``corpus_domini``;
            Marittimi art. 12: ``08-16``), once when it is a holiday too.
        half_days: Days owing half a quota (``MM-DD`` or ``good_friday``;
            Marittimi art. 12 c. 5: the semifestive days).
        sunday_paid: The day codes paid when the holiday falls on a Sunday, in
            place of ``holidays``, which keep the rest day and the coincident
            holidays (Unionchimica art. 19: the holidays on a Sunday are in
            the minimum since 1994, the civil holidays of the law stay paid);
            ``None`` for ``holidays`` on every day.
        unworked_day_levels: Levels paid by the hour whose worker is paid a
            holiday on a weekday without hours in ``Employment.work_pattern``
            too (Lavoro domestico art. 16 c. 2: "indipendentemente dal fatto
            che in tali giornate fosse prevista, o meno, la prestazione
            lavorativa"); the pay of the month holds the others.
        unpaid_in_suspension: Day codes not paid on a day of a disciplinary
            suspension (:mod:`~.suspension.rules`; Turismo art. 127 c. 6).
        unpaid_reasons: The ``AbsenceEvent.reason`` codes of the absences those
            days are not paid in (Commercio art. 157: also an unjustified
            absence and any other cause imputable to the worker).
        former_days: Days no longer a holiday whose service is paid a further
            daily quota (:mod:`~.further.rules`; Portieri art. 79, nota).
        former_days_by_hour: Days no longer a holiday (``MM-DD``) paid as the hours
            of one, out of the percentages, to a worker paid by the hour
            (:mod:`~.former.services`; Edilizia ANCE art. 17: 4 November).
        paid_in_sickness: Whether a listed holiday in a sickness is paid a
            further daily quota beside the pay of the sickness (art. 79 c. 4).
        paid_in_ferie: Whether a listed weekday holiday inside a span of ferie
            pays an extra daily quota (Vigilanza art. 85).
        ferie_holidays_consume_days: A holiday in ferie counts toward the stated
            length of leave rather than extending its calendar span.
        permit_on_request: Day codes whose further day the worker may take as a
            paid permit instead (:mod:`~.permit.rules`; FISM art. 65).
        subsector_only_holidays: Holiday codes paid only for listed employer
            subsectors; an unstated subsector retains the quota.
        statutory_only_roles: Roles (``Employment.roles``) the clause does not
            pay: their holders keep the civil holidays of the law, at the quota
            of the clause (Chimica art. 11: the day more is for the "lavoratore
            giornaliero" and the "addetto al turno 2x5 o 2x6").
        by_category: The clause of a worker category in place of this one
            (operai paid in hours, impiegati a 26th); on a CCNL that has it
            an unknown category reads no clause.
        legacy_section: The clause of an employer of the legacy section
            (``EmployerProfile.legacy_section_applicable``) in place of this
            one (Logistica art. 71: the holidays on a Sunday only, a 26th).
        provenance: The CCNL clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    holidays: tuple[str, ...]
    added_from: tuple[AddedHolidays, ...] = ()
    divisor: Decimal | None = Field(default=None, gt=0)
    excluded: frozenset[str] = frozenset()
    ex_november_fourth: ExHolidayPay | None = None
    on_rest_day: bool = False
    rest_day_banked: bool = False
    sunday_banked: bool = False
    on_saturday: bool = False
    on_coincident_holiday: bool = False
    exclude_compensatory_rest_day: bool = False
    fourth_november_on_sunday: bool = False
    annual_share: Decimal | None = Field(default=None, gt=0, le=1)
    week_days_divisors: tuple[WeekDaysDivisor, ...] = ()
    ccnl_days: tuple[str, ...] = ()
    half_days: tuple[str, ...] = ()
    hours: Decimal | None = Field(default=None, gt=0)
    week_hours_divisor: Decimal | None = Field(default=None, gt=0)
    sunday_paid: tuple[str, ...] | None = None
    unworked_day_levels: tuple[str, ...] = ()
    unpaid_in_suspension: tuple[str, ...] = ()
    unpaid_reasons: tuple[str, ...] = (DISCIPLINARY_SUSPENSION,)
    former_days: tuple[str, ...] = ()
    former_days_on_request: bool = False
    former_days_by_hour: tuple[str, ...] = ()
    paid_in_sickness: bool = False
    paid_in_ferie: bool = False
    ferie_holidays_consume_days: bool = False
    permit_on_request: tuple[str, ...] = ()
    statutory_only_roles: tuple[str, ...] = ()
    subsector_only_holidays: dict[str, tuple[str, ...]] = Field(default_factory=dict)
    by_category: dict[WorkerCategory, SundayHolidayPay] = Field(default_factory=dict)
    legacy_section: SundayHolidayPay | None = None
    provenance: RuleProvenance

    def holidays_on(self, day: date) -> frozenset[str]:
        """Return the day codes the clause pays on ``day``.

        Returns:
            The holidays, with those added from ``day`` or earlier; on a
            Sunday, ``sunday_paid`` when the clause has it.
        """
        if self.sunday_paid is not None and day.weekday() == _SUNDAY:
            return frozenset(self.sunday_paid)
        added = (
            code for a in self.added_from if a.valid_from <= day for code in a.holidays
        )
        return frozenset((*self.holidays, *added))

    def for_subsector(self, subsector: str | None) -> SundayHolidayPay:
        """Keep restricted holidays for an unstated or eligible subsector.

        Returns:
            The clause with ineligible holiday quotas removed.
        """
        if subsector is None or not self.subsector_only_holidays:
            return self
        kept = tuple(
            code
            for code in self.holidays
            if code not in self.subsector_only_holidays
            or subsector in self.subsector_only_holidays[code]
        )
        return self.model_copy(update={"holidays": kept})

    def for_roles(self, roles: frozenset[str] | None) -> SundayHolidayPay:
        """Return the clause as it pays a worker holding ``roles``.

        Returns:
            The clause itself, or for a holder of one of
            ``statutory_only_roles`` its civil holidays of the law alone.
        """
        if not roles or roles.isdisjoint(self.statutory_only_roles):
            return self
        law = tuple(code for code in self.holidays if code in STATUTORY)
        return self.model_copy(
            update={"holidays": law, "added_from": (), "sunday_paid": None}
        )
