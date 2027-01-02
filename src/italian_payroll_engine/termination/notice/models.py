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
from typing import Annotated, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.employment.period.inputs import (
    DismissalGround,
    TerminationCause,
)
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.termination.notice.band.models import NoticeBand
from italian_payroll_engine.termination.notice.band.rules import (
    applies,
    covers,
    fits,
    in_force,
)
from italian_payroll_engine.termination.notice.fixed_term.models import (
    FixedTermEnd,
    FixedTermResignation,
)
from italian_payroll_engine.termination.notice.fixed_term.ratio.models import (
    ContractNoticeRatio,
)
from italian_payroll_engine.termination.notice.intermittent.models import (
    IntermittentNotice,
)
from italian_payroll_engine.termination.notice.ownership.models import (
    OwnershipChange,
    OwnershipDoubling,
)
from italian_payroll_engine.termination.notice.protection.models import ProbationNotice
from italian_payroll_engine.termination.notice.resignation.models import (
    JustCauseResignation,
)
from italian_payroll_engine.termination.notice.training.models import TrainingExtension
from italian_payroll_engine.termination.notice.types import NoticeAbsence, NoticeStart
from italian_payroll_engine.termination.notice.validators import grows, ladders

__all__ = ["NoticeRules"]


class NoticeLevelByRole(BaseModel):
    """Use another level's notice table, but keep the worker's own pay base."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    level: str
    role: str
    table_level: str
    provenance: RuleProvenance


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
        open_on_resignation: Whether the text leaves open that they suspend the
            notice of a resignation too (Confapi art. 75: "le giornate di
            mancata prestazione", of both parties): the run changes no amount
            and names the other reading.
        start_deferred_on_dismissal: Whether a dismissal notice may not
            start during a documented sickness, work injury or ferie, and
            starts after them instead (FIAVET art. 190 c. 4).
        death_minimum_service_years: Conventional minimum years for the TFR
            and notice owed on the death of a permanent worker past probation
            to an eligible survivor; None when no such clause applies.
        tfr_base: Whether the indemnity is in the TFR base by the CCNL;
            ``None`` when the CCNL does not say, and then it is out of it
            (Cass. 19 January 2023 n. 1581).  A band may say otherwise
            (:attr:`.NoticeBand.tfr_base`).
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
        apprentice_resignation_initial_level: Whether an apprentice's
            resignation notice uses the employer-stated initial grade rather
            than the current grade (Rubber Art. 2 A c. 15).
        apprentice_initial_level_until: Last hire date of the apprentices that
            clause is for; ``None`` for all (the rubber renewal of 2025 drops
            "iniziale" for the hires from 2026).
        apprentice_end_months: Calendar months of notice only when the
            employer withdraws at the end of apprenticeship (ABI art. 36 c. 8).
        apprentice_end_days: Calendar days of notice of a withdrawal at the
            end of an apprenticeship, from its term (FIPE art. 60 c. 4).
        apprentice_end_by_level: Whether that notice is instead the one of
            the level and the service, from the same term (Edilizia
            industria, apprenticeship annex: "con preavviso decorrente dal
            medesimo termine", its length by arts. 32 and 71 "con
            riferimento al livello di inquadramento dell'apprendista").
        fixed_term_end: The indemnity of a fixed-term contract ended before
            its term (Turismo art. 211, Pubblici esercizi arts. 96-97);
            ``None`` when the CCNL sets none.
        fixed_term_resignation: The notice a fixed-term worker owes who
            resigns before the term; ``None`` when the CCNL sets none, and
            the notice of art. 2118 c.c. ends an open-ended contract only.
        protected_resignation_month_end: Pay through the end of the calendar
            month on a certified resignation in maternity protection (ABI
            art. 88 c. 3). The caller states certification with a role.
        protected_resignation_is_reading: Whether the indemnity of a
            resignation in the protected period of a parent (D.Lgs. 151/2001
            art. 55 c. 1) is a reading the text leaves open, which the run
            names (Lavoro domestico: art. 62 does not list art. 55).
        doubled_after_maternity_days: Days after the maternity leave within
            which a dismissal has twice the notice (Lavoro domestico art. 40
            c. 2: "prima del trentunesimo giorno", 30); ``None`` for none.
        housed_bands: The bands of a worker who has an independent dwelling
            of the employer (``Employment.service_lodging``), in place of
            ``bands`` (Lavoro domestico art. 40 c. 3); empty for none.
        apprentices_excluded: Whether the ordinary notice does not apply to
            an active apprentice and the agreement gives no substitute.
        apprentice_bands: The bands of an apprentice, in place of ``bands``
            (Chimica PMI art. 62: "un mese"); empty for none.
        probation_notice: The notice within the probation of some workers.
        dismissal_without_notice_role: Caller-certified circumstance of a
            dismissal for which the CCNL excludes the indemnity.
        apprentice_probation_notice: That of the apprentices (FISM art. 27.5).
        worker_debt_without_ratei: Whether the worker who resigns without
            notice owes the monthly pay alone, without the ratei of the
            extra months (Farmacie private art. 75: "una somma corrispondente
            alla retribuzione di fatto del periodo", where art. 69 adds the
            ratei for the employer); ``False`` owes the same pay.
        conventional_seniority_max_months: The most months of conventional
            seniority the notice of a dismissal counts
            (``NoticeIndemnityEvent.conventional_seniority_months``;
            Commercio, Allegato 6: "cumulabili fino al limite di trentasei
            mesi"); ``None`` for a CCNL that adds none.
        early_end_indemnity: Whether an employer that ends the notice of a
            resignation early, by its own choice, owes the days left
            (Commercio art. 256, Turismo art. 189 c. 2); ``False`` when the
            text frees it (FISM art. 88: "senza obbligo di corresponsione");
            ``None`` when the text was not read or does not say.
        early_end_categories: The categories that clause is of (Area meccanica
            artigianato art. 67, the impiegati); empty for all of them.
        intermittent: The notice of a dismissed intermittent worker.
        service_from_hire: Whether the bands count the service of this
            employment alone (:func:`.own_service`).
        prior_operaio_shares: Fraction of former operaio service credited by
            current role or category code. The first matching role in data
            order takes precedence over the category. Requires
            ``SeniorityFact.operaio_months`` (zero for none).
        former_service_assumed_none: Whether months not stated count as none,
            with a notice, instead of stopping the indemnity.
        apprentice_current_level: Whether the notice of an apprentice is that
            of the level of the training period (Legno 2016, PDF p. 32:
            "categoria di appartenenza al momento della risoluzione"), that of
            the destination when no band of it is for the category.
        hourly_elements: Whether the pay of the indemnity counts the elements
            paid by the hour (Edilizia ANCE art. 24 n. 5: "ogni altro compenso
            di carattere continuativo").
        ownership_change: What a worker who resigns after a change of owner has.
        ownership_doubling: The notice of the employer after such a change.
        exempt_endings: Sourced exemptions for certified contractual endings.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    bands: tuple[NoticeBand, ...] = Field(min_length=1)
    starts: NoticeStart = NoticeStart.DAY_AFTER
    starts_from: date | None = None
    starts_before: NoticeStart = NoticeStart.DAY_AFTER
    suspended_by: tuple[NoticeAbsence, ...] = ()
    suspended_on: tuple[TerminationCause, ...] = (
        TerminationCause.DISMISSAL,
        TerminationCause.RESIGNATION,
    )
    open_on_resignation: bool = False
    start_deferred_on_dismissal: bool = False
    tfr_base: bool | None = None
    death_minimum_service_years: int | None = Field(default=None, ge=1)
    seasonal_bands: tuple[NoticeBand, ...] = ()
    part_month_from_days: int | None = Field(default=None, ge=1, le=30)
    training_extensions: tuple[TrainingExtension, ...] = ()
    apprentice_end_days: int | None = Field(default=None, ge=1)
    apprentice_resignation_initial_level: bool = False
    apprentice_initial_level_until: date | None = None
    apprentice_end_months: int | None = Field(default=None, ge=1)
    apprentice_end_by_level: bool = False
    fixed_term_end: FixedTermEnd | None = None
    fixed_term_resignation: FixedTermResignation | None = None
    fixed_term_contract_notice: ContractNoticeRatio | None = None
    protected_resignation_is_reading: bool = False
    protected_resignation_month_end: bool = False
    incapacity_resignation_without_notice: bool = False
    doubled_after_maternity_days: int | None = Field(default=None, ge=1)
    housed_bands: tuple[NoticeBand, ...] = ()
    apprentices_excluded: bool = False
    apprentice_bands: tuple[NoticeBand, ...] = ()
    probation_notice: ProbationNotice | None = None
    dismissal_without_notice_role: str | None = None
    apprentice_probation_notice: ProbationNotice | None = None
    worker_debt_without_ratei: bool = False
    conventional_seniority_max_months: int | None = Field(default=None, ge=1)
    early_end_indemnity: bool | None = None
    early_end_categories: tuple[WorkerCategory, ...] = ()
    intermittent: IntermittentNotice | None = None
    service_from_hire: bool = False
    prior_operaio_share: Decimal | None = Field(default=None, gt=0, le=1)
    prior_operaio_shares: dict[str, Annotated[Decimal, Field(gt=0, le=1)]] = Field(
        default_factory=dict
    )
    former_service_assumed_none: bool = False
    apprentice_current_level: bool = False
    hourly_elements: bool = False
    ownership_change: OwnershipChange | None = None
    just_cause_resignation: JustCauseResignation | None = None
    ownership_doubling: OwnershipDoubling | None = None
    exempt_endings: dict[TerminationCause, RuleProvenance] = Field(default_factory=dict)
    provenance: RuleProvenance
    levels_by_role: tuple[NoticeLevelByRole, ...] = ()

    def level_override(
        self, level: str, roles: frozenset[str]
    ) -> NoticeLevelByRole | None:
        """Look up the notice table for a protected cohort.

        Returns:
            The first substitution for this level and role, if any.
        """
        return next(
            (r for r in self.levels_by_role if r.level == level and r.role in roles),
            None,
        )

    @model_validator(mode="after")
    def _band_only_start(self) -> Self:
        if self.starts is NoticeStart.NEXT_WORKING_WEEK:
            msg = "set the next working week start on the scheduled-hour band"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _one_apprentice_level(self) -> Self:
        if self.apprentice_current_level and self.apprentice_resignation_initial_level:
            msg = "the notice of an apprentice is of the first or the current level"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if self.apprentice_end_by_level and self.apprentice_end_days is not None:
            msg = "the notice at the end of the training is in days or by level"
            raise ValueError(msg)
        apart = ("seasonal_bands", "housed_bands", "apprentice_bands")
        for name in apart:
            if bands := getattr(self, name):
                type(self).model_validate({
                    **self.__dict__,
                    **dict.fromkeys(apart, ()),
                    "bands": bands,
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

    def names(self, level: str, category: WorkerCategory | None) -> bool:
        """Return whether some band is of ``level`` for a worker of ``category``.

        Returns:
            ``True`` for a band of the level that names the category or none,
            and for any band of the level when the category is not known.
        """
        return any(
            level in b.levels
            and (not b.categories or category is None or category in b.categories)
            for b in self.bands
        )

    def start_of(self, band: NoticeBand, received_on: date) -> NoticeStart:
        """Return the day the notice of ``band`` starts from, for an act.

        Returns:
            The start of the band or of the CCNL; :attr:`starts_before` for an
            act received before :attr:`starts_from`.
        """
        if self.starts_from is not None and received_on < self.starts_from:
            return self.starts_before
        return band.starts or self.starts

    def in_tfr_base(self, band: NoticeBand) -> bool:
        """Return whether the indemnity of ``band`` is in the TFR base.

        Returns:
            What the band says, else what the CCNL does; ``False`` when
            neither says.
        """
        said = self.tfr_base if band.tfr_base is None else band.tfr_base
        return said is True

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
        ``months_of_service``; a worker with ``roles`` some band of the
        level is for takes only those bands; a band of some weekly hours is
        for a worker of ``weekly_hours`` within them; a band of some days of
        receipt is for an act ``received_on`` within them.

        Returns:
            The first band whose ceiling the service does not exceed;
            ``None`` when the CCNL sets no notice for the level, the cause or
            the category (an unknown category matches only the bands that
            name none).
        """
        mine = roles.intersection(
            r
            for b in self.bands
            if applies(b, level, cause, category, hired_on, ground)
            for r in b.roles
        )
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
