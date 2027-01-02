"""A band of the notice a CCNL sets, by level, cause and length of service."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.termination.notice.service.steps.rules import (
    AnnualNoticeSteps,
)
from italian_payroll_engine.termination.notice.types import NoticeStart

__all__ = ["NoticeBand"]


class NoticeBand(BaseModel):
    """The notice of some levels up to a length of service.

    Attributes:
        levels: Level codes the band applies to.
        causes: The terminations the band applies to.
        up_to_months: Longest service in months the band covers,
            inclusive; ``None`` for any longer service.  The service is
            measured to the day: a service of 60 months and 10 days is
            beyond a ceiling of 60 months ("oltre i cinque anni").
        completed_months: Whether the ceiling counts completed months
            only, a part of a month dropped (BCC art. 84 "per ogni
            successivo anno", ANIA art. 69 "non hanno ancora compiuto"):
            then 59 months and 20 days is within a ceiling of 59.
        months: Calendar months of notice.
        days: Further days of notice.
        indemnity_months: Monthly pays owed for a notice not given;
            ``None`` pays the months and days of the band, a day as a
            thirtieth of a month.
        indemnity_hours: Conventional full-time hours paid for the whole
            calendar term, over the full-time divisor (Confapi Lapidei art. 69).
        categories: The worker categories the band applies to; empty for
            every category (Alimentari art. 72 sets apart impiegati,
            intermedi and operai of the same level).
        starts: The day the notice of the band starts from, when it is not
            the one of the CCNL (Alimentari: the operai from any day).
        hired_from: First hire day of the cohort the band applies to,
            inclusive; ``None`` for any earlier hire (Impiegati agricoli art.
            51: the staff "assunto a decorrere dal 7 luglio 2021").
        acts_from: First day an act must be received on for the band to
            apply (Pulizia artigianato art. 50: the new operai terms "per i
            licenziamenti e le dimissioni effettuate a decorrere dal 1°
            febbraio 2026"); ``None`` for any earlier act.
        acts_until: Last day of receipt the band applies to, inclusive;
            ``None`` for any later act.
        hired_until: Last hire day of the cohort, inclusive; ``None`` for any
            later hire.
        grounds: The dismissal grounds the band applies to (ABI allegato 6,
            Federcasse art. 84); empty for any.
        working_days: Whether :attr:`days` are working days of the worker
            (Acconciatura art. 38: "20 giorni lavorativi"), not calendar days.
        scheduled_hours: The calendar days span whole contractual weeks;
            price only the unworked hours of the worker's stated schedule.
        six_day_week: With :attr:`working_days`, the days are those of a
            six-day week of fixed hours (Alimentari PMI art. 58: "6 giorni
            (40 ore)"; on five days they are "riproporzionati in ragione del
            coefficiente 1,2 fermi restando i valori orari"): a five-day week
            counts the days over 1.2, and the indemnity is the six-day one.
        saturday_counts: With :attr:`working_days`, the days are Monday to
            Saturday on a week of five days too (Cineaudiovisivo art. 2: "in
            caso di adozione della settimana corta, il sabato [...] non
            lavorati saranno considerati giorni lavorativi", each a sixth of
            the weekly hours).
        month_working_days: With :attr:`working_days`, the days of a month
            their pay is of on a five-day week, in place of 22 (Area
            comunicazione art. 63: "la retribuzione delle ore lavorative
            mancanti", eight a day and 173 a month: 173 / 8 = 21.625); six
            fifths of them on six days, 25.95 in place of 26, since a day is
            then of six hours and forty minutes.  ``None`` keeps 22 and 26.
        tfr_base: Whether the indemnity of the band is in the TFR base, in
            place of :attr:`.NoticeRules.tfr_base` (Metalmeccanico
            artigianato: art. 67 of the impiegati says so, art. 62 of the
            operai does not); ``None`` follows it.
        roles: The worker roles the band is for (Alimentari art. 72: the
            ``intermedio`` of level 2 and 3A); a worker with one of the roles
            some band names takes only those bands, the others the bands
            that name none.
        weekly_hours_from: Fewest contractual weekly hours of the worker the
            band is for (Lavoro domestico art. 40: "rapporti non inferiori a
            25 ore settimanali"); ``None`` for any.
        weekly_hours_below: The weekly hours the worker's stay below ("per i
            rapporti inferiori alle 25 ore settimanali"); ``None`` for any.
        days_per_year: The notice is these days for each year of service,
            a year counted in twelfths (Assaeroporti art. G38: "giorni 20
            per ogni anno di anzianità"; :mod:`.service.rules`).
        minimum_days: With :attr:`days_per_year`, the shortest notice in
            days, a month counting 30 (art. G38: "un minimo di 2 mesi", 60).
        maximum_days: With :attr:`days_per_year`, the longest notice in days.
        annual_steps: Capped annual increments added to the base calendar term.
        notice_divisor: Divide the base term and increments by this number;
            one keeps the full term, four gives a quarter.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    causes: tuple[TerminationCause, ...] = Field(min_length=1)
    up_to_months: int | None = Field(default=None, ge=1)
    months: int = Field(default=0, ge=0)
    days: int = Field(default=0, ge=0)
    indemnity_months: Decimal | None = Field(default=None, gt=Decimal(0))
    indemnity_hours: Decimal | None = Field(default=None, gt=Decimal(0))
    categories: tuple[WorkerCategory, ...] = ()
    starts: NoticeStart | None = None
    hired_from: date | None = None
    hired_until: date | None = None
    acts_from: date | None = None
    acts_until: date | None = None
    working_days: bool = False
    scheduled_hours: bool = False
    six_day_week: bool = False
    saturday_counts: bool = False
    month_working_days: Decimal | None = Field(default=None, gt=Decimal(0))
    tfr_base: bool | None = None
    grounds: tuple[DismissalGround, ...] = ()
    completed_months: bool = False
    roles: tuple[str, ...] = ()
    weekly_hours_from: int | None = Field(default=None, ge=1)
    weekly_hours_below: int | None = Field(default=None, ge=1)
    days_per_year: int | None = Field(default=None, ge=1)
    minimum_days: int | None = Field(default=None, ge=1)
    maximum_days: int | None = Field(default=None, ge=1)
    annual_steps: AnnualNoticeSteps | None = None
    notice_divisor: int = Field(default=1, ge=1)

    @property
    def hours(self) -> tuple[int | None, int | None]:
        """The weekly hours of the band, ``(None, None)`` for any."""
        return self.weekly_hours_from, self.weekly_hours_below

    @property
    def acts(self) -> tuple[date | None, date | None]:
        """The days of receipt of the band, ``(None, None)`` for any."""
        return self.acts_from, self.acts_until

    @property
    def cohort(self) -> tuple[date | None, date | None]:
        """The hire days of the band, ``(None, None)`` for any hire."""
        return self.hired_from, self.hired_until

    @model_validator(mode="after")
    def _has_length(self) -> Self:
        if not self.months and not self.days and self.days_per_year is None:
            msg = "a notice band needs months, days or days per year of notice"
            raise ValueError(msg)
        if self.six_day_week and not self.working_days:
            msg = "six_day_week is a count of working days"
            raise ValueError(msg)
        if self.saturday_counts and (self.six_day_week or not self.working_days):
            msg = "saturday_counts is a count of working days, not converted"
            raise ValueError(msg)
        if (self.annual_steps is not None or self.notice_divisor != 1) and (
            self.working_days
            or self.days_per_year is not None
            or self.indemnity_months is not None
        ):
            msg = (
                "annual steps and divisors require a calendar term without an override"
            )
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _scheduled_weeks(self) -> Self:
        if self.starts is NoticeStart.NEXT_WORKING_WEEK and not self.scheduled_hours:
            msg = "the next working week start requires scheduled-hour notice"
            raise ValueError(msg)
        if self.scheduled_hours and any((
            self.days % 7,
            self.months,
            self.working_days,
            self.days_per_year,
            self.annual_steps,
            self.notice_divisor != 1,
            self.indemnity_months,
        )):
            msg = "scheduled hours require whole calendar weeks without overrides"
            raise ValueError(msg)
        return self
