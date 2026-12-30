"""Apprenticeship contract, whose pay the CCNL apprenticeship rules derive."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Literal

from italian_payroll_engine.validators import (
    parse_enum,
    require_bool,
    require_date,
    require_decimal,
    require_instance,
    require_int,
    require_str,
)

__all__ = ["Apprentice", "ApprenticeshipProgramme", "DualHours"]

_CONTRACT_FEATURE = "contract_type"
_ZERO = Decimal(0)


class ApprenticeshipProgramme(StrEnum):
    """Kind of apprenticeship (D.Lgs. 81/2015 artt. 43-45).

    Attributes:
        PROFESSIONALISING: Apprendistato professionalizzante (art. 44).
        FIRST_LEVEL: Apprendistato per la qualifica e il diploma
            professionale, il diploma di istruzione secondaria superiore e
            il certificato di specializzazione tecnica superiore (art. 43).
        THIRD_LEVEL: Apprendistato di alta formazione e di ricerca (art. 45).
    """

    PROFESSIONALISING = "professionalising"
    FIRST_LEVEL = "first_level"
    THIRD_LEVEL = "third_level"


@dataclass(frozen=True, slots=True)
class DualHours:
    """Hours of a first- or third-level apprentice over a stretch of time.

    The pay of the stretch weighs each kind of hour by its share of the
    total (D.Lgs. 81/2015 art. 43 c. 7, art. 45 c. 3).

    Attributes:
        school: Hours of training in the educational institution, which
            the employer does not pay.
        company_training: Hours of training the employer provides.
        work: Hours of work at the employer.

    Raises:
        InvalidInputError: When an hour count is negative, or all are 0.
    """

    school: Decimal
    company_training: Decimal
    work: Decimal

    def __post_init__(self) -> None:  # noqa: D105
        for name in ("school", "company_training", "work"):
            require_decimal(
                getattr(self, name),
                f"DualHours.{name}",
                feature=_CONTRACT_FEATURE,
                minimum=_ZERO,
            )
        require_decimal(
            self.total,
            "DualHours total",
            feature=_CONTRACT_FEATURE,
            positive=True,
        )

    @property
    def total(self) -> Decimal:
        """Hours of the three kinds together."""
        return self.school + self.company_training + self.work


@dataclass(frozen=True, slots=True)
class Apprentice:
    """Apprenticeship contract; salary is derived from CCNL apprenticeship rules.

    Attributes:
        months_elapsed: Months of apprenticeship service elapsed so far,
            ``>= 0``.  Used to look up the applicable ``apprenticeship_pct``
            in the CCNL percentage track, or the under-classification level
            in under-classification tracks.
        track: Name of the CCNL apprenticeship track to apply. Required
            only when more than one track covers the destination level;
            ``None`` lets the engine select the unique applicable track.
        programme: Kind of apprenticeship; a first- or third-level one
            is paid by the CCNL ``dual_apprenticeship`` tracks.
        school_year: Year of the school or training course the apprentice
            attends, for a CCNL that pays a first-level apprentice by it;
            ``None`` when not stated.
        programme_months: Length in months of the whole apprenticeship,
            for a CCNL that pays by the half of the programme or by its
            length, or whose printed term the contract shortens; ``None``
            when not stated.
        training_ends_on: Last date of training communicated by the employer,
            including any suspension extensions; ``None`` when not stated.
        suspension_days: Length of each continuous sickness, injury or other
            qualifying suspension. An empty tuple explicitly states none;
            ``None`` means unknown. A CCNL with a threshold extends the end
            by the whole length of each event above that threshold; it may ask
            that they reach a total (Acconciatura: 60 days).
        hours: Hours of the month by kind, for a first- or third-level
            apprentice; on an extra-month run, the hours of the period the
            ratei accrue over.  ``None`` when not stated.
        ratei_hours: Hours by kind of the period the extra-month ratei
            accrue over, for a first- or third-level apprentice whose final
            settlement pays its month at ``hours`` and the ratei at these.
            ``None`` when not stated.
        failed_title_extension_start_month: First month (zero-based from
            contract start) of an extension following failure to obtain the
            qualification. ``None`` when no such extension applies. Only
            tracks with a rule for this outcome can pay the extension.
        advancement_held: Whether the school objectives of the previous
            year were not met, for a dual track that then pays the year at
            the previous year's rate (accordo interconfederale artigianato
            1 febbraio 2018, point 9: "riceverà anche per il successivo anno
            di apprendistato la percentuale retributiva percepita durante
            l'anno precedente").
        fixed_term: Whether the apprenticeship has a term, as a seasonal
            one may (D.Lgs. 81/2015 art. 44 c. 5); an apprenticeship is
            otherwise permanent (art. 41 c. 1).  A CCNL that keeps the
            seniority increments to permanent workers pays none to it.
        objective_one_area: Whether the workplace is in an Objective 1
            area of Regulation (EEC) 2081/93, for a CCNL that pays its
            apprentices there by other percentages (Calzaturiero 2024 art.
            23: "Nelle aree di cui all'obiettivo 1 [...] 70% [...] 80% [...]
            90%"); ``None`` when not stated.
        prior_rate: Rate of the professionalising apprenticeship at its
            end, for a dual track with an entry floor (Formazione
            professionale Allegato 13 b: "non può essere inferiore a quella
            percepita al termine dell'apprendistato professionalizzante");
            ``None`` states that none preceded it.
        initial_level: Level stated at the start of training, for agreements
            whose resignation notice uses that level instead of today's level.
        levels_below: Levels below the destination the hiring contract
            classifies the apprentice at, for a CCNL that leaves it to the
            contract within a limit (Gomma Plastica art. 2 c. 8: at most
            two); ``None`` when not stated.
        valuation_passed: Whether the apprentice was found fit for the
            higher level, for a CCNL whose first period ends earlier for who
            is (Lavanderie industriali art. 45: 12 months in place of 20);
            ``None`` when not stated: the whole first period, with a notice.
        months_as_of: Date anchoring ``months_elapsed``. The pay band uses
            the hire anniversaries reached by the first of the competence month
            (:func:`~italian_payroll_engine.employment.apprentice.rules.on_month`).
            ``None`` keeps the stated count in a single run. A year plan dates
            it at the hire in the plan year or 1 January.
        month_end_advance: Internal adjustment for detecting training completion
            inside a month. Set by ``on_month``, not supplied by the caller.
        hired_on_unemployment_benefit: Whether the apprentice was hired
            under D.Lgs. 81/2015 art. 47 c. 4, from mobility or an
            unemployment benefit, which keeps no contribution benefit after
            the training (c. 7); ``None`` when not stated, read only in the
            twelve months after the training.

    Raises:
        InvalidInputError: When a field has the wrong type or range.
    """

    months_elapsed: int
    track: str | None = None
    programme: ApprenticeshipProgramme = ApprenticeshipProgramme.PROFESSIONALISING
    school_year: int | None = None
    programme_months: int | None = None
    training_ends_on: date | None = None
    suspension_days: tuple[int, ...] | None = None
    hours: DualHours | None = None
    ratei_hours: DualHours | None = None
    failed_title_extension_start_month: int | None = None
    advancement_held: bool = False
    fixed_term: bool = False
    objective_one_area: bool | None = None
    prior_rate: Decimal | None = None
    levels_below: int | None = None
    initial_level: str | None = None
    valuation_passed: bool | None = None
    months_as_of: date | None = None
    hired_on_unemployment_benefit: bool | None = None
    type: Literal["apprentice"] = field(default="apprentice", init=False)
    month_end_advance: int = field(default=0, init=False, repr=False)

    def __post_init__(self) -> None:  # noqa: D105
        require_int(
            self.months_elapsed,
            "Apprentice.months_elapsed",
            feature=_CONTRACT_FEATURE,
            minimum=0,
        )
        require_date(
            self.months_as_of,
            "Apprentice.months_as_of",
            feature=_CONTRACT_FEATURE,
            optional=True,
        )
        require_str(
            self.initial_level,
            "Apprentice.initial_level",
            feature=_CONTRACT_FEATURE,
            non_blank=True,
            optional=True,
        )
        require_str(
            self.track,
            "Apprentice.track",
            feature=_CONTRACT_FEATURE,
            non_blank=True,
            optional=True,
        )
        object.__setattr__(
            self,
            "programme",
            parse_enum(
                self.programme,
                ApprenticeshipProgramme,
                "Apprentice.programme",
                feature=_CONTRACT_FEATURE,
            ),
        )
        for name in ("school_year", "programme_months"):
            require_int(
                getattr(self, name),
                f"Apprentice.{name}",
                feature=_CONTRACT_FEATURE,
                minimum=1,
                optional=True,
            )
        require_instance(
            self.training_ends_on,
            date,
            "Apprentice.training_ends_on",
            feature=_CONTRACT_FEATURE,
            optional=True,
        )
        if self.suspension_days is not None:
            require_instance(
                self.suspension_days,
                tuple,
                "Apprentice.suspension_days",
                feature=_CONTRACT_FEATURE,
            )
            for days in self.suspension_days:
                require_int(
                    days,
                    "Apprentice.suspension_days",
                    feature=_CONTRACT_FEATURE,
                    minimum=1,
                )
        require_int(
            self.levels_below,
            "Apprentice.levels_below",
            feature=_CONTRACT_FEATURE,
            minimum=0,
            optional=True,
        )
        require_int(
            self.failed_title_extension_start_month,
            "Apprentice.failed_title_extension_start_month",
            feature=_CONTRACT_FEATURE,
            minimum=1,
            optional=True,
        )
        for name in ("hours", "ratei_hours"):
            require_instance(
                getattr(self, name),
                DualHours,
                f"Apprentice.{name}",
                feature=_CONTRACT_FEATURE,
                optional=True,
            )
        for name in ("fixed_term", "advancement_held"):
            require_bool(
                getattr(self, name), f"Apprentice.{name}", feature=_CONTRACT_FEATURE
            )
        require_decimal(
            self.prior_rate,
            "Apprentice.prior_rate",
            feature=_CONTRACT_FEATURE,
            minimum=Decimal(0),
            maximum=Decimal(1),
            optional=True,
        )
        for name in (
            "objective_one_area",
            "hired_on_unemployment_benefit",
            "valuation_passed",
        ):
            if getattr(self, name) is not None:
                require_bool(
                    getattr(self, name),
                    f"Apprentice.{name}",
                    feature=_CONTRACT_FEATURE,
                )
