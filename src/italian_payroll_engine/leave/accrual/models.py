"""The facts of a month the accrual of the leave reads."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from italian_payroll_engine.leave.accrual.patron.rules import PatronDay

__all__ = ["AccrualFacts", "MonthService"]


@dataclass(frozen=True)
class MonthService:
    """Days of a month the worker served toward the leave accrual.

    Attributes:
        served: Days of the employment in the month, less the days of the
            absences that suspend the accrual.
        days: Calendar days of the month.
        known: Whether every absence of the month states its effect on the
            accrual.
        working: Days from Monday to Saturday among the ``served`` ones, the
            days worked counted in twenty-sixths.
        weekdays: Days from Monday to Friday among the ``served`` ones.
        month_weekdays: Days from Monday to Friday of the month.
    """

    served: int
    days: int
    known: bool = True
    working: int = 0
    weekdays: int = 0
    month_weekdays: int = 1

    @property
    def whole(self) -> bool:
        """Whether the worker served every day of the month."""
        return self.served >= self.days


@dataclass(frozen=True)
class AccrualFacts:
    """Facts of a run the accrual of its month reads.

    Attributes:
        year: Competence year of the run.
        month: Competence month of the run.
        service: Days of the month served.
        headcount: Employees of the employer.
        hired_on: First day of the employment, ``None`` when not stated.
        seniority_months: Months of recognised service, ``None`` when not
            known.
        operaio_months: Those served as an operaio before the passage to
            impiegato (``SeniorityFact.operaio_months``).
        part_time_ratio: Weekly hours over the full-time hours of a part
            time worker, ``None`` for a full-time worker.
        full_time_week: Full-time weekly hours of the contract, ``None``
            when not stated.
        subsector: Sub-sector of the employer, ``None`` when not stated.
        qualifying_shifts: Whether the worker works in a system of at least
            15 weekly shifts including night and/or weekend shifts; ``None``
            when unknown.
        weekly_shifts: Weekly shifts of the rotation, ``None`` when unknown.
        roles: Role codes of the worker (``Employment.roles``), ``None`` when
            not stated.
        entry_pay: Whether the worker was hired on the entry pay of the CCNL
            (``Permanent.entry_pay``; Studi art. 56, the contratto di
            reimpiego).
        seasonal_term: Whether the contract is a seasonal or peak fixed term
            (Pubblici esercizi artt. 89-90), ``None`` when not known.
        patron: The patron day of an employer that replaced that holiday
            with permits, ``None`` when it keeps the holiday.
        apprentice_half: Whether an apprentice has served half the
            apprenticeship; ``None`` for any other worker.
        apprenticeship_over: Whether the worker is an apprentice whose
            training has ended (the run goes on as a permanent contract).
        first_level: Whether the worker is a first-level apprentice.
        festivities: Abolished festivities of the month served.
        scheduled_festivities: Served abolished festivities on a scheduled
            ordinary working day, with whole unpaid days excluded.
        quadro: Whether the worker belongs to the quadro category.
        employment: Days of the employment alone, the absences left in;
            ``None`` for :attr:`service`.
        unpaid_share: Share of the working days of the month without pay.
        parental_share: The same share, the days of a parental leave among
            the absences.
        paid: Days of the employment less every day without any pay; ``None``
            for :attr:`service`.
        paid_no_parental: The same days, those of a parental leave taken off
            too; ``None`` for :attr:`service`.
        worked: The same days, less those of an ordinary sickness; ``None`` for
            :attr:`service`.
        ferie_service: The days served that mature the ferie above the four
            weeks of the law, in a month with sick days past the comporto that
            mature those alone; ``None`` for :attr:`service`.
        permit_service: The days served that mature the permits, in a month with
            sick days that do not, by its month rule; ``None`` for
            :attr:`service`.
        week_days: Days of ferie in a week: the working days of the full-time
            week, or five where the CCNL counts them in fifths.
        hours_ratio: Part-time ratio of the month the days accrued keep,
            ``None`` under a CCNL that does not pay them at it.
        vertical_week_ratio: Working days in the part-time week divided by
            those in the full-time week, ``None`` for horizontal schedules.
        worked_weeks: Weeks ending in this month with a served working day,
            from the employment period and the known whole-day absences.
        sick_twelfths: Calendar-year sickness adjustment in monthly twelfths.
    """

    year: int
    month: int
    service: MonthService
    headcount: int
    hired_on: date | None = None
    seniority_months: int | None = None
    operaio_months: int | None = None
    part_time_ratio: Decimal | None = None
    full_time_week: Decimal | None = None
    fixed_term: bool = False
    subsector: str | None = None
    qualifying_shifts: bool | None = None
    weekly_shifts: int | None = None
    roles: frozenset[str] | None = None
    entry_pay: bool = False
    seasonal_term: bool | None = False
    patron: PatronDay | None = None
    apprentice_half: bool | None = None
    apprenticeship_over: bool = False
    first_level: bool = False
    festivities: int = 0
    scheduled_festivities: int = 0
    quadro: bool = False
    employment: MonthService | None = None
    unpaid_share: Decimal = Decimal(0)
    parental_share: Decimal = Decimal(0)
    paid: MonthService | None = None
    paid_no_parental: MonthService | None = None
    worked: MonthService | None = None
    ferie_service: MonthService | None = None
    permit_service: MonthService | None = None
    week_days: int = 5
    hours_ratio: Decimal | None = None
    vertical_week_ratio: Decimal | None = None
    worked_weeks: int = 0
    weekly_absent_days: tuple[date, ...] = ()
    sick_twelfths: Decimal = Decimal(0)

    @property
    def last_day(self) -> date:
        """Last day of the competence month."""
        return date(self.year, self.month, self.service.days)

    def months_since_hire(self) -> int | None:
        """Return the whole months from the hire to the end of the month.

        Returns:
            The months completed on the last day of the competence month,
            ``None`` without a hire date.
        """
        hired = self.hired_on
        if hired is None:
            return None
        end = self.last_day
        months = (end.year - hired.year) * 12 + end.month - hired.month
        return months if end.day >= hired.day else months - 1
