"""Run-scoped facts supplied for a single payroll period."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

from italian_payroll_engine.collection.validators import items_of_type, tuple_of
from italian_payroll_engine.compensation.attendance.models import AnnualAttendance
from italian_payroll_engine.compensation.home_work.inputs import HomeWorkFacts
from italian_payroll_engine.compensation.presence.inputs import (
    validate_duty_days,
    validate_presence_days,
    validate_qualifying_days,
)
from italian_payroll_engine.employment.fact.hours.inputs import ContributableHours
from italian_payroll_engine.event.facade import WORK_EVENT_TYPES
from italian_payroll_engine.family.inputs import FamilyComposition
from italian_payroll_engine.period.facts.holiday.inputs import PaidHolidayDays
from italian_payroll_engine.surtax.jurisdiction.types import check_surtax_codes
from italian_payroll_engine.termination.notice.inputs import single_notice
from italian_payroll_engine.territorial.province.validators import check_province_code
from italian_payroll_engine.validators import (
    reject,
    require_date,
    require_decimal,
    require_instance,
    require_instances,
    require_int,
    require_str,
)
from italian_payroll_engine.variable_pay.commission.inputs import CommissionFacts

if TYPE_CHECKING:
    from collections.abc import Mapping

    from italian_payroll_engine.event.facade import WorkEvent


def _hours(value: object, path: str) -> Decimal:
    """Return ``value`` when it is a number of hours of at least zero.

    Returns:
        The hours; another value raises ``InvalidInputError``.
    """
    if not isinstance(value, Decimal):
        reject(path, "a Decimal of at least 0", value, feature="period_facts")
    require_decimal(value, path, feature="period_facts", minimum=Decimal(0))
    return value


@dataclass(frozen=True)
class PeriodFacts:
    """Facts that hold in one payroll run.

    Attributes:
        qualifying_second_level_paid: Gross amount for this worker under the
            company agreement implementing the clause of an annual guarantee
            (Uniontessile art. 12 C for art. 12 ter), for its reference period.
            State zero if no such treatment applies; ``None`` leaves it unstated.
        contributable_hours: Hours worked and paid in the run that are
            subject to INPS contributions.  Required for domestic CCNLs.
        ordinary_hours_worked: Ordinary hours actually worked in the month,
            sickness, ferie, permits, festività and other paid absences
            left out: the hours a CCNL with ``hourly_pay`` pays its worker
            (the operai of the building CCNLs) and the base of the Prevedi
            contractual contribution of an operaio.  ``None`` is unknown:
            an operaio then has a ``missing_fact`` blocker.  An
            ``AbsenceEvent`` of a worker paid by the hour is rejected: its
            hours are already left out of them.  A CCNL that counts the month
            from the calendar (Portieri, levels B, D2 and D4) reads them as the
            hours to pay: the ferie and the paid permits in them, the holidays
            left out; ``None`` counts them, less the absences of the run.
        earlier_ordinary_hours: Ordinary hours worked in each month of the
            employment before the one of the run, the oldest first, read for
            an operaio of the building CCNLs hired from 1 October 2025: in
            the fourth month, which pays the Prevedi contribution of the
            first three, and in the last month of an employment of up to
            three.  ``None`` is unknown: a ``missing_fact`` blocker there.
        commission: Fixed part and averages of a worker paid by commission;
            ``None`` for any other.  State it in every run of whoever is
            paid by commission, zero included: a commission of an earlier
            month is not seen.
        agreed_diaria_average: Average monthly diaria fissa, whole, of the
            twelve months before (or of the shorter service), of a level
            whose agreed diaria is pay in part (Commercio protocollo
            operatori di vendita art. 11: half).  The engine pays that part
            in the extra months, on the ferie and the paid permits, taken or
            paid at their deadline, in the CCNL pay of sickness, injury,
            maternity and gender-violence leave, in the residual leave and in
            the notice.
            Leave it out of ``CommissionFacts``; zero states no diaria
            fissa, or one still paid on the days of absence.  ``None`` is unknown:
            those runs pay none of it, with a notice.
        agreed_diaria_days: Paid days of the month without the diaria fissa
            that no event states, on which the same part of its average is
            pay, a 26th of the month each (Commercio arts. 213 and 214): the
            weekday holidays not spent travelling, the union permits and
            assemblies, the working days at a poll, the leaves for a death or
            serious illness in the family or for a marriage; not the days
            inside another absence.  ``None`` is unknown: a regular run with
            an average pays none, with a notice; zero states none.
        supplementary_average: Average monthly plain pay of supplementary hours
            settled later, over the twelve months of the institute (ASSIV art. 61).
            None adds nothing; zero explicitly states none. Paid in both extra
            months, paid ferie days and residual ferie, not in ordinary wages.
        prior_year_work_allowances: Gross allowances named by the clause,
            received in the calendar year before the run, whole: a CCNL that pays
            them on the ferie adds a 312th of them to each day taken, above a
            daily minimum. Funzioni locali 2025-2027 art. 30 c. 1-bis: shift,
            external service and working conditions, from EUR 3 a day; Funzioni
            centrali 2025-2027 art. 21 c. 1-bis: shift alone, from EUR 5. Zero
            is none; ``None`` is unknown: a run with ferie pays none, with a
            notice.
        shift_premium_average: Average monthly premium of the shifts that are
            not occasional (Unimatica arts. 114 and 115): for the tredicesima
            over the months of the year that mature it, for an absence over the
            months worked before it.  Leave out the premium of a Sunday worked
            with a rest on another day (art. 115).  The tredicesima and its
            ratei, the sickness, injury and maternity, the notice, a holiday on a
            Sunday and the residual leave hold it; zero is none.  ``None`` is
            unknown: a ``missing_fact`` blocker there for a worker on shifts
            (``Employment.weekly_shifts``, ``qualifying_shifts``, a shift of the
            run), else none is paid.
        service_percentage_pay: Gross percentage of service received in the
            month by a worker the CCNL pays by it (Pubblici esercizi arts.
            166-179, role ``percentualista``), overtime and holidays
            included, before any day paid on the table; it takes the place
            of the paga base.  ``None`` is unknown: the run then has a
            ``missing_fact`` blocker.  Zero is a month without percentage.
        solidarity_lost_tfr_pay: TFR-relevant pay lost to a solidarity contract
            for any worker, under art. 2120 c. 3 c.c. and art. 21 c. 5
            D.Lgs. 148/2015, regardless of collective agreement
            in this month. The caller supplies the amount of the lost pay, not
            the already earned pay; it is not taxable remuneration.
        home_work: What the work handed back in the month earned a home worker by
            the piecework tariffs (Comunicazione art. 54, role
            ``lavorante_a_domicilio``): it takes the place of the monthly pay.
            ``None`` is unknown: the run then has a ``missing_fact`` blocker.
        thirteenth_reduced_ratei: Lost twelfths in earlier months whose reduced-pay
            absences an isolated thirteenth run cannot see. Zero confirms none;
            ``None`` leaves them unknown and triggers a nonblocking notice.
        thirteenth_shift_months: Months the worker was on shifts, of those the
            tredicesima of the run pays, a fraction above 15 days counted
            whole, for a CCNL that puts the average shift premium in it
            (Chimica art. 10); whole months only for the Lubrificanti e GPL
            ("dodicesimi interi").  ``None`` is unknown: every matured month
            counts, with a notice.
        fourteenth_shift_months: The same for the quattordicesima, of the twelve
            months it is of, for a CCNL that puts a monthly shift indemnity in it
            (Chimica, Lubrificanti e GPL artt. 9/10), whole months only.
        ferie_shift_share: Part of the months in which the ferie of the run matured
            that were on the shifts or on the night work, 0 to 1: nine months of
            twelve are 0.75.  For a CCNL that puts the premium in the ferie by
            twelfths of that year (Tessile-moda artigianato arts. 43 and 46; a month
            with two weeks of it counts whole).  ``None`` is unknown: the whole
            premium is paid, with a notice.
        piecework_hourly_average: Average hourly profit (utile di cottimo) over
            the paga base of the quarter before, of a worker paid by piecework
            (Federmeccanica, Confapi).  The engine pays it in the CCNL pay of
            sickness, injury and maternity and puts it in the TFR base of the
            protected absences.  The same average as
            ``PieceworkEvent.average_profit`` with the guarantee ``"average"``,
            which the two must agree on.  Zero for none; ``None`` is unknown:
            those runs pay none, with a notice.
        hourly_pay_elements: Sum of additional hourly remuneration elements
            applicable to contractual hourly pay, excluding monthly elements
            already in monthly pay: the permits paid at their deadline, and
            the amount a territorial agreement or a better condition adds to
            a national hourly rate the worker is paid by (Turismo extra, art.
            155).  ``None`` means unknown, zero confirms none.
        paid_holiday_days: Caller-stated eligible holidays in this run, distinct
            from hours worked; ``None`` leaves holiday treatment unrequested.
        presence_days: Days actually present at work in this month, for a home
            worker the days paid; ``None`` means not supplied, zero means no
            qualifying days.
        allowance_eligible_days: Days qualifying under a daily allowance that may
            count specified absences; ``None`` means unknown and zero means none.
        site_presence_days: Those of them at the contractual work site; ``None``
            means not supplied.
        cash_duty_days: Employer-certified pairs of cash-desk hours and scheduled
            hours for each qualifying day. ``None`` means unknown; empty means none.
        qualifying_presence_days: Certified days or day fractions per allowance
            code. State zero when an applicable code has no qualifying days.
            An omitted code is unknown, not ordinary attendance.
        annual_attendance: Certified worked and protected day counts for the
            annual award in its due pay month, or for the award year running
            at the end of the employment in its last run, where the agreement
            pays it. ``None`` means unknown.
        agile_work_days: Employer-confirmed dates worked in formal agile
            mode, not any day worked away from the usual site.
        weekly_rest_days: Days of weekly rest of the month, for a worker whose
            rest rotates: a holiday is compared with them, not with
            ``Employment.weekly_rest_day``.  Empty states no day of rest;
            ``None`` a rest that does not rotate.
        holidays_as_permit: Day codes (``MM-DD``, ``patron``) of the holidays of
            the month the worker takes as a paid permit, in the place of the
            further day of pay, where the CCNL gives the choice (Cooperative
            sociali art. 60: ``11-04``).  The day of permit needs no event;
            one never taken is paid: leave its code out.  Empty: each holiday
            is paid.
        events: Variable work events of the run, each one of the
            :data:`~italian_payroll_engine.event.types.WorkEvent` types; a list becomes
            a tuple.
        regione: ISO 3166-2:IT region code for the regional surtax, e.g. ``"IT-45"``,
            ``"IT-BZ"`` / ``"IT-TN"`` for the autonomous provinces.  ``None`` is
            unknown: when the employer withholds, a ``residence_unknown`` decision and
            a ``requirement_unresolved`` blocker on ``addizionale_regionale``.
        comune_belfiore: Belfiore code for the municipal surtax, e.g. ``"F257"``.
            ``None`` is unknown: the same on ``addizionale_comunale``.
        work_province: ISO 3166-2:IT code of the province where the worker
            works (the site, or the Cassa Edile area), e.g. ``"IT-RG"``.  It
            selects the provincial tables of a CCNL that declares a
            ``territorial_family``; it is not the tax residence
            (``regione``, ``comune_belfiore``).  ``None`` is unknown.
        meal_benefit_days: Days verified as eligible for an electronic
            contractual meal voucher (including the employer's canteen and
            shift conditions). ``None`` is unknown: a CCNL with a daily meal
            rate reports a missing fact; zero declares no eligible days.
            Exclude absences from the count. Paper vouchers have different
            tax limits and must not be declared here.
        family_composition: Dependents for the Art. 12 TUIR deductions.
            ``None`` is unknown: when the employer withholds, a
            ``requirement_unresolved`` blocker on ``family_deductions``;
            ``FamilyComposition()`` states that there is no dependant.  Its
            children also select the fringe-benefit threshold: the higher
            one when a child is within the own-income limit of art. 12
            c. 2 TUIR (L. 207/2024 art. 1 c. 390).

    Raises:
        InvalidInputError: When a field is not of its type, an event is not
            a work event, or a surtax code is malformed.
    """

    contributable_hours: ContributableHours | None = None
    ordinary_hours_worked: ContributableHours | None = None
    earlier_ordinary_hours: tuple[Decimal, ...] | None = None
    paid_holiday_days: PaidHolidayDays | None = None
    hourly_pay_elements: Decimal | None = None
    commission: CommissionFacts | None = None
    agreed_diaria_average: Decimal | None = None
    agreed_diaria_days: Decimal | None = None
    shift_premium_average: Decimal | None = None
    supplementary_average: Decimal | None = None
    prior_year_work_allowances: Decimal | None = None
    thirteenth_presence_average: Decimal | None = None
    service_percentage_pay: Decimal | None = None
    home_work: HomeWorkFacts | None = None
    solidarity_lost_tfr_pay: Decimal | None = None
    thirteenth_shift_months: int | None = None
    thirteenth_reduced_ratei: Decimal | None = None
    fourteenth_shift_months: int | None = None
    ferie_shift_share: Decimal | None = None
    piecework_hourly_average: Decimal | None = None
    presence_days: int | None = None
    site_presence_days: int | None = None
    allowance_eligible_days: int | None = None
    cash_duty_days: tuple[tuple[Decimal, Decimal], ...] | None = None
    qualifying_presence_days: Mapping[str, Decimal] | None = None
    annual_attendance: AnnualAttendance | None = None
    holidays_as_permit: tuple[str, ...] = ()
    weekly_rest_days: frozenset[date] | None = None
    agile_work_days: tuple[date, ...] = ()
    events: tuple[WorkEvent, ...] = ()
    regione: str | None = None
    comune_belfiore: str | None = None
    work_province: str | None = None
    meal_benefit_days: int | None = None
    meal_voucher_count: int | None = None
    meal_voucher_cost: Decimal | None = None
    standard_meal_cost: Decimal | None = None
    qualifying_second_level_paid: Decimal | None = None
    project_paid_ytd: Decimal | None = None
    annual_cap_salary: Decimal | None = None
    foreign_service: bool = False
    foreign_iis_monthly: Decimal | None = None
    family_composition: FamilyComposition | None = None

    def __post_init__(self) -> None:  # noqa: D105
        feature = "period_facts"
        require_instances(
            "PeriodFacts",
            (
                (
                    "contributable_hours",
                    self.contributable_hours,
                    ContributableHours,
                    True,
                ),
                (
                    "ordinary_hours_worked",
                    self.ordinary_hours_worked,
                    ContributableHours,
                    True,
                ),
                ("paid_holiday_days", self.paid_holiday_days, PaidHolidayDays, True),
                ("commission", self.commission, CommissionFacts, True),
                ("home_work", self.home_work, HomeWorkFacts, True),
                (
                    "family_composition",
                    self.family_composition,
                    FamilyComposition,
                    True,
                ),
            ),
            feature=feature,
        )
        require_str(self.regione, "PeriodFacts.regione", feature=feature, optional=True)
        require_str(
            self.comune_belfiore,
            "PeriodFacts.comune_belfiore",
            feature=feature,
            optional=True,
        )
        for name in (
            "agreed_diaria_average",
            "agreed_diaria_days",
            "shift_premium_average",
            "supplementary_average",
            "prior_year_work_allowances",
            "thirteenth_presence_average",
            "service_percentage_pay",
            "piecework_hourly_average",
            "solidarity_lost_tfr_pay",
            "foreign_iis_monthly",
            "meal_voucher_cost",
            "standard_meal_cost",
            "qualifying_second_level_paid",
            "project_paid_ytd",
            "annual_cap_salary",
        ):
            require_decimal(
                getattr(self, name),
                f"PeriodFacts.{name}",
                feature=feature,
                minimum=Decimal(0),
                optional=True,
            )
        require_instances(
            "PeriodFacts",
            (("foreign_service", self.foreign_service, bool, False),),
            feature=feature,
        )
        require_decimal(
            self.ferie_shift_share,
            "PeriodFacts.ferie_shift_share",
            feature=feature,
            minimum=Decimal(0),
            maximum=Decimal(1),
            optional=True,
        )
        require_decimal(
            self.thirteenth_reduced_ratei,
            "PeriodFacts.thirteenth_reduced_ratei",
            feature=feature,
            minimum=Decimal(0),
            maximum=Decimal(12),
            optional=True,
        )
        require_decimal(
            self.hourly_pay_elements,
            "PeriodFacts.hourly_pay_elements",
            feature=feature,
            minimum=Decimal(0),
            optional=True,
        )
        if self.earlier_ordinary_hours is not None:
            path = "PeriodFacts.earlier_ordinary_hours"
            hours = tuple_of(self.earlier_ordinary_hours, path, _hours, feature=feature)
            object.__setattr__(self, "earlier_ordinary_hours", hours)
        validate_presence_days(
            self.presence_days,
            self.site_presence_days,
            owner="PeriodFacts",
            eligible_days=self.allowance_eligible_days,
        )
        validate_duty_days(self.cash_duty_days, owner="PeriodFacts")
        validate_qualifying_days(self.qualifying_presence_days, owner="PeriodFacts")
        require_instance(
            self.annual_attendance,
            AnnualAttendance,
            "PeriodFacts.annual_attendance",
            feature="period_facts",
            optional=True,
        )
        most_of = {
            "meal_benefit_days": 31,
            "meal_voucher_count": 31,
            "thirteenth_shift_months": 12,
            "fourteenth_shift_months": 12,
        }
        for name, most in most_of.items():
            require_int(
                getattr(self, name),
                f"PeriodFacts.{name}",
                feature=feature,
                minimum=0,
                maximum=most,
                optional=True,
            )
        codes = tuple_of(
            self.holidays_as_permit,
            "PeriodFacts.holidays_as_permit",
            items_of_type(str, feature=feature),
            feature=feature,
        )
        if len(set(codes)) != len(codes):
            path = "PeriodFacts.holidays_as_permit"
            reject(path, "each holiday once", codes, feature=feature)
        object.__setattr__(self, "holidays_as_permit", codes)
        if self.weekly_rest_days is not None:
            path = "PeriodFacts.weekly_rest_days"
            days = self.weekly_rest_days
            if not isinstance(days, (set, frozenset, list, tuple)):
                reject(path, "a collection of dates", days, feature=feature)
            for day in days:
                require_date(day, path, feature=feature)
            object.__setattr__(self, "weekly_rest_days", frozenset(days))
        agile_days = tuple_of(
            self.agile_work_days,
            "PeriodFacts.agile_work_days",
            items_of_type(date, feature=feature),
            feature=feature,
        )
        object.__setattr__(self, "agile_work_days", agile_days)
        events = tuple_of(
            self.events,
            "PeriodFacts.events",
            items_of_type(WORK_EVENT_TYPES, feature=feature, name="a WorkEvent"),
            feature=feature,
        )
        object.__setattr__(self, "events", events)
        single_notice(events)
        check_surtax_codes(self.regione, self.comune_belfiore)
        check_province_code(self.work_province)
