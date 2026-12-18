"""The notice a CCNL sets for the end of an open-ended employment.

Art. 2118 c.c. leaves the notice to the collective agreement: each band of
the CCNL names the levels it applies to, the longest service it covers,
the length of the notice and the indemnity owed in its place, in monthly
pays (mensilità).  The notice runs from the day after the act is received
when the CCNL says so.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from ccnl_engine.employment.category.models import WorkerCategory
from ccnl_engine.employment.period.inputs import DismissalGround, TerminationCause
from ccnl_engine.provenance.source.rule.models import RuleProvenance
from ccnl_engine.termination.notice.band.rules import applies, covers, fits, in_force
from ccnl_engine.termination.notice.fixed_term.models import FixedTermEnd
from ccnl_engine.termination.notice.training.models import TrainingExtension
from ccnl_engine.termination.notice.types import NoticeAbsence, NoticeStart
from ccnl_engine.termination.notice.validators import grows, ladders

__all__ = ["NoticeBand", "NoticeRules"]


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
        six_day_week: With :attr:`working_days`, the days are those of a
            six-day week of fixed hours (Alimentari PMI art. 58: "6 giorni
            (40 ore)"; on five days they are "riproporzionati in ragione del
            coefficiente 1,2 fermi restando i valori orari"): a five-day week
            counts the days over 1.2, and the indemnity is the six-day one.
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
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...] = Field(min_length=1)
    causes: tuple[TerminationCause, ...] = Field(min_length=1)
    up_to_months: int | None = Field(default=None, ge=1)
    months: int = Field(default=0, ge=0)
    days: int = Field(default=0, ge=0)
    indemnity_months: Decimal | None = Field(default=None, gt=Decimal(0))
    categories: tuple[WorkerCategory, ...] = ()
    starts: NoticeStart | None = None
    hired_from: date | None = None
    hired_until: date | None = None
    acts_from: date | None = None
    acts_until: date | None = None
    working_days: bool = False
    six_day_week: bool = False
    grounds: tuple[DismissalGround, ...] = ()
    completed_months: bool = False
    roles: tuple[str, ...] = ()
    weekly_hours_from: int | None = Field(default=None, ge=1)
    weekly_hours_below: int | None = Field(default=None, ge=1)
    days_per_year: int | None = Field(default=None, ge=1)
    minimum_days: int | None = Field(default=None, ge=1)
    maximum_days: int | None = Field(default=None, ge=1)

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
        return self


class NoticeRules(BaseModel):
    """The notice of a CCNL, by level, cause and length of service.

    Attributes:
        bands: The bands; for a level and a cause, ordered by
            ``up_to_months`` with the open-ended band last.
        starts: The day the notice starts from.
        starts_from: The first day an act must be received on for
            :attr:`starts` to apply; an act received earlier starts the day
            after, under the text the CCNL replaced (RSA AIOP art. 66: the
            1st or the 16th only from the effect of the CCNL of 10 December
            2026); ``None`` for any act.
        suspended_by: The documented absences that keep the notice from
            starting and interrupt it (Assofarm art. 43 c. 6: sickness and
            injury); empty when none does.
        suspended_on: The causes whose notice those absences suspend
            (Orafi: "nel caso di licenziamento"); both by default.
        start_deferred_on_dismissal: Whether a dismissal notice may not
            start during a documented sickness, work injury or ferie, and
            starts after them instead (FIAVET art. 190 c. 4).
        tfr_base: Whether the indemnity is in the TFR base by the CCNL;
            ``None`` when the CCNL does not say, and then it is out of it
            (Cass. 19 January 2023 n. 1581).
        seasonal_bands: The bands of a seasonal business, in place of
            ``bands`` when the employer chooses ``seasonal`` for the option
            ``seasonal_business`` (Industria turistica art. 331: fifteen
            days); empty when the CCNL sets none.
        part_month_from_days: A part of a month of service of at least these
            days counts as a whole month, for the band and for the days per
            year (Assaeroporti art. G38: "computandosi come mese intero la
            frazione di mese pari o superiore ai 15 giorni"); ``None``
            counts the service to the day.
        training_extensions: What a resignation notice gains after the
            training the employer gave (CED art. 194), in order: for a
            level, the most hours first, then by service.
        apprentice_end_days: Calendar days of notice of a withdrawal at the
            end of an apprenticeship, from its term (FIPE art. 60 c. 4).
        fixed_term_end: The indemnity of a fixed-term contract ended before
            its term (Turismo art. 211, Pubblici esercizi arts. 96-97);
            ``None`` when the CCNL sets none.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[NoticeBand, ...] = Field(min_length=1)
    starts: NoticeStart = NoticeStart.DAY_AFTER
    starts_from: date | None = None
    suspended_by: tuple[NoticeAbsence, ...] = ()
    suspended_on: tuple[TerminationCause, ...] = (
        TerminationCause.DISMISSAL,
        TerminationCause.RESIGNATION,
    )
    start_deferred_on_dismissal: bool = False
    tfr_base: bool | None = None
    seasonal_bands: tuple[NoticeBand, ...] = ()
    part_month_from_days: int | None = Field(default=None, ge=1, le=30)
    training_extensions: tuple[TrainingExtension, ...] = ()
    apprentice_end_days: int | None = Field(default=None, ge=1)
    fixed_term_end: FixedTermEnd | None = None
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if self.seasonal_bands:
            type(self).model_validate({
                **self.__dict__,
                "bands": self.seasonal_bands,
                "seasonal_bands": (),
            })
        for level, cause, category, cohort, grounds, roles, hours, acts in ladders(
            self.bands
        ):
            ceilings = [
                b.up_to_months
                for b in self.bands
                if (b.cohort, b.grounds, b.roles, b.hours, b.acts)
                == (cohort, grounds, roles, hours, acts)
                and applies(
                    b, level, cause, category, cohort[0] or cohort[1], *grounds[:1]
                )
            ]
            if not grows(ceilings):
                msg = (
                    f"the notice bands of level {level} ({category}) on "
                    f"{cause.value} must grow in service, each ceiling once, "
                    "the last open-ended"
                )
                raise ValueError(msg)
        return self

    def start_of(self, band: NoticeBand, received_on: date) -> NoticeStart:
        """Return the day the notice of ``band`` starts from, for an act.

        Returns:
            The start of the band or of the CCNL; the day after for an act
            received before :attr:`starts_from`.
        """
        if self.starts_from is not None and received_on < self.starts_from:
            return NoticeStart.DAY_AFTER
        return band.starts or self.starts

    @property
    def roles(self) -> frozenset[str]:
        """The worker roles some band is for."""
        return frozenset(r for b in self.bands for r in b.roles)

    @property
    def by_hours(self) -> bool:
        """Whether some band applies only to some weekly hours."""
        return any(b.hours != (None, None) for b in self.bands)

    @property
    def grounded(self) -> bool:
        """Whether some band applies only to some dismissal grounds."""
        return any(b.grounds for b in self.bands)

    def band(
        self,
        level: str,
        cause: TerminationCause,
        months_of_service: int,
        category: WorkerCategory | None = None,
        hired_on: date | None = None,
        ground: DismissalGround | None = None,
        *,
        part_month: bool = False,
        roles: frozenset[str] = frozenset(),
        weekly_hours: Decimal | None = None,
        received_on: date | None = None,
    ) -> NoticeBand | None:
        """Return the band of ``level``, ``cause`` and ``category`` for a service.

        ``part_month`` tells whether the service runs some days past
        ``months_of_service``; a worker with ``roles`` some band is for takes
        only those bands; a band of some weekly hours is for a worker of
        ``weekly_hours`` within them; a band of some days of receipt is for
        an act ``received_on`` within them.

        Returns:
            The first band whose ceiling the service does not exceed;
            ``None`` when the CCNL sets no notice for the level, the cause or
            the category (an unknown category matches only the bands that
            name none).
        """
        mine = roles & self.roles
        return next(
            (
                b
                for b in self.bands
                if applies(b, level, cause, category, hired_on, ground)
                and (bool(set(b.roles) & mine) if mine else not b.roles)
                and fits(b, weekly_hours)
                and in_force(b, received_on)
                and covers(b, months_of_service, part_month=part_month)
            ),
            None,
        )
