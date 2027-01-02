"""Apprenticeship rule models.

A CCNL carries a list of *tracks*. Each track applies to one or more
destination levels and is either percentage-based (``type="percentage"``)
or under-classification (``type="under_classification"``). Use the
:data:`ApprenticeshipTrack` union annotation; Pydantic selects the variant
via the ``"type"`` discriminator.
"""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.apprentice.inputs import ApprenticeshipProgramme
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import validate_open_sequence

_ONE: Decimal = Decimal(1)
_ZERO: Decimal = Decimal(0)


class ApprenticeshipPeriod(BaseModel):
    """A single time-bounded entry in a percentage-based apprenticeship table."""

    model_config = ConfigDict(extra="forbid", frozen=True)

    months_from: int = Field(ge=0)
    months_until: int | None
    percentage: Decimal

    @model_validator(mode="after")
    def _check_bounds(self) -> Self:
        _check_month_bounds(self.months_from, self.months_until)
        if not (_ZERO < self.percentage <= _ONE):
            msg = f"percentage must be in (0, 1], got {self.percentage}"
            raise ValueError(msg)
        return self


class UnderClassificationPeriod(BaseModel):
    """A single time-bounded entry in an under-classification apprenticeship table.

    ``levels_below`` is the number of classification levels (by ``order``)
    below the destination level at which the apprentice is paid; ``0`` means
    the destination level itself. ``midpoint_to_destination`` pays the
    arithmetic mean between that level and the destination level.  ``half``
    names the half of the programme (1 or 2) the period pays, in place of
    its months, for a CCNL that splits any length of apprenticeship in two
    (the track then reads ``Apprentice.programme_months``).  ``percentage``
    pays that share of the level's pay (ABI art. 36: the destination
    tabellare "corrispondente, al netto", the gross whose net under the
    apprentice rate equals the qualified worker's); ``None`` pays it whole.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    months_from: int = Field(ge=0)
    months_until: int | None
    levels_below: int = Field(ge=0)
    percentage: Decimal | None = Field(default=None, gt=0, le=1)
    midpoint_to_destination: bool = False
    half: Literal[1, 2] | None = None

    @model_validator(mode="after")
    def _check_bounds(self) -> Self:
        _check_month_bounds(self.months_from, self.months_until)
        return self


def _check_month_bounds(months_from: int, months_until: int | None) -> None:
    if months_until is not None and months_until <= months_from:
        msg = (
            f"months_until ({months_until}) must be strictly greater "
            f"than months_from ({months_from})"
        )
        raise ValueError(msg)


def _validate_period_sequence(
    periods: Sequence[ApprenticeshipPeriod | UnderClassificationPeriod],
) -> None:
    validate_open_sequence(
        periods,
        lambda p: p.months_from,
        lambda p: p.months_until,
        "apprenticeship periods",
    )
    if periods[0].months_from != 0:
        msg = (
            f"first apprenticeship period must start at months_from=0, "
            f"got {periods[0].months_from}"
        )
        raise ValueError(msg)


def _validate_destination_levels(levels: Sequence[str]) -> None:
    if not levels:
        msg = "destination_levels must not be empty"
        raise ValueError(msg)
    if len(levels) != len(set(levels)):
        msg = f"destination_levels must be unique, got: {list(levels)}"
        raise ValueError(msg)


def _validate_extension(
    over_days: int | None, total_days: int | None, training_months: int | None
) -> None:
    if over_days is not None and training_months is None:
        msg = "a suspension extension requires training_months"
        raise ValueError(msg)
    if total_days is not None and over_days is None:
        msg = "suspension_extension_total_days needs suspension_extension_over_days"
        raise ValueError(msg)


class SectorDestinations(BaseModel):
    """The levels a track of every sector opens in one of them.

    Attributes:
        levels: Destination levels of the apprentices of the sub-sector.
        provenance: Source of the limit.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    levels: tuple[str, ...]
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check(self) -> Self:
        _validate_destination_levels(self.levels)
        return self


class ApprenticeshipPercentage(BaseModel):
    """Percentage-based apprenticeship track.

    ``reference_level`` is the level whose pay the percentages apply to when it is not
    the destination level itself (Edilizia Artigianato: level 2 or 3); a period of
    100%, after the training, pays the destination level. ``objective_one`` marks the
    track of the apprentices working in an Objective 1 area
    (``Apprentice.objective_one_area``): a CCNL with such a track pays its other
    tracks outside those areas. ``named_only`` marks a track paid only when
    ``Apprentice.track`` names it, kept in every sub-sector when it names none
    (Tessile-moda artigianato art. 68 p. 6). ``signed_before`` dates such a track of
    the older contracts (Edilizia PMI art. 94 S). ``whole_elements`` lists the
    allowances the percentage does not reduce whatever their
    ``apprenticeship_pct_relevant`` (Edilizia art. 92: provincial mensa and trasporto).
    ``programme`` restricts this percentage track to the stated apprenticeship
    programme; ``None`` retains the ordinary programme-independent selection.
    ``maximum_months`` is the contractual maximum, not a payroll termination date.
    ``categories`` limits the track to those, if any. ``training_months`` and
    ``suspension_extension_over_days`` date the qualified pay as in
    :class:`ApprenticeshipUnderClassification` (Studi professionali arts. 28 and 30).
    ``destinations_by_subsector`` replaces ``destination_levels`` in a sub-sector
    that opens fewer of them (Tessile-moda artigianato art. 68 p. 3, Concia).
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    type: Literal["percentage"] = "percentage"
    name: str
    destination_levels: tuple[str, ...]
    periods: tuple[ApprenticeshipPeriod, ...]
    reference_level: str | None = None
    categories: tuple[WorkerCategory, ...] = ()
    subsectors: tuple[str, ...] = ()
    destinations_by_subsector: dict[str, SectorDestinations] = Field(
        default_factory=dict
    )
    objective_one: bool = False
    named_only: bool = False
    signed_before: date | None = None
    programme: ApprenticeshipProgramme | None = None
    whole_elements: tuple[str, ...] = ()
    maximum_months: int | None = Field(default=None, ge=1)
    training_months: int | None = Field(default=None, ge=1)
    suspension_extension_over_days: int | None = Field(default=None, ge=0)
    suspension_extension_total_days: int | None = Field(default=None, ge=1)
    description: str | None = None
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check(self) -> Self:
        _validate_destination_levels(self.destination_levels)
        _validate_extension(
            self.suspension_extension_over_days,
            self.suspension_extension_total_days,
            self.training_months,
        )
        _validate_period_sequence(self.periods)
        return self


class ApprenticeshipUnderClassification(BaseModel):
    """Under-classification apprenticeship track.

    ``stated_by_contract`` marks a CCNL that leaves the level to the hiring
    contract within a limit (Gomma Plastica art. 2 c. 8: "non potrà essere
    inferiore per più di due livelli"): the apprentice states the levels
    below (``Apprentice.levels_below``) and the ``levels_below`` of each
    period is the most the CCNL allows from its month.

    ``skipped_levels`` names, by worker category, the levels an apprentice
    of that category does not count below the destination (Cooperative
    agricole art. 24: "Per gli apprendisti con qualifica di impiegato non
    si terrà conto del 5° livello riferito soltanto a qualifiche operaie").
    ``categories`` limits the track to apprentices of those categories;
    empty covers every one.  ``seasonal`` marks the track of the
    apprentices hired for seasonal cycles through fixed-term contracts
    (D.Lgs. 81/2015 art. 44 c. 5): a CCNL with such a track pays it to a
    fixed-term apprentice (``Apprentice.fixed_term``) and its other tracks
    to the permanent ones.  ``term_months`` is the printed term the periods
    describe, for a CCNL whose individual contract may set a shorter one
    (Multiservizi Allegato 8: "la durata sarà ridotta di 6 mesi"): a stated
    ``Apprentice.programme_months`` scales the months elapsed to it.

    ``training_months`` dates conversion to qualified pay at the destination
    level; unlike ``term_months`` it closes the training phase. When
    ``suspension_extension_over_days`` is stated, each continuous suspension
    longer than that many days extends the training by its full length.
    ``suspension_extension_total_days`` is the least those suspensions reach
    together (Acconciatura art. 25 point 6-bis: 60 days, in periods of 10).
    An unknown extension at completion must not pay another apprentice month.

    ``level_groups`` puts the levels in groups (Chimica categories A-F):
    the ``levels_below`` of a period then count groups, the period paying
    the highest level of the group.  ``minimum_by_group`` pays, in place of
    the base salary of that level, the minimo of its group:
    Chimica, stesura of 22/9/2012 art. 3 A, "Minimo contrattuale senza
    I.P.O." of the category, the IPO of the position left out; empty pays
    the base salary.  ``midpoint_month_second`` pays the month that holds
    the midpoint of an odd programme by halves as the second half (Chimica:
    decision of 2026-12-07, worker-favourable reading), and with
    ``term_months`` the month a period starts within as that period.

    ``valuation_months`` is the month of the first period from which a
    positive valuation brings the second one (Lavanderie industriali art.
    45, renewal of 19 May 2026: "l'idoneità a passare al modulo superiore al
    termine di 12 mesi", a first period of 20): the apprentice states it in
    ``Apprentice.valuation_passed``.

    ``qualified_sickness`` gives the apprentice who names the track the
    sickness pay of the qualified (Commercio, revisione legale, art. 5).

    ``ladder`` lists the levels lowest first, when ``Level.order`` is not theirs
    (Chimica, Lubrificanti e GPL: the F above the G).

    ``named_only`` keeps an explicitly stated schedule out of automatic selection.

    ``excluded_elements`` lists the codes of the allowances of the level an
    apprentice is not paid (Chimica art. 3 A 7: "per gli stessi non è
    previsto l'EDR"); the worker who completes the training is.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    type: Literal["under_classification"] = "under_classification"
    name: str
    named_only: bool = False
    destination_levels: tuple[str, ...]
    periods: tuple[UnderClassificationPeriod, ...]
    subsectors: tuple[str, ...] = ()
    stated_by_contract: bool = False
    skipped_levels: dict[WorkerCategory, tuple[str, ...]] = Field(default_factory=dict)
    ladder: tuple[str, ...] = ()
    categories: tuple[WorkerCategory, ...] = ()
    seasonal: bool = False
    term_months: int | None = Field(default=None, ge=1)
    training_months: int | None = Field(default=None, ge=1)
    suspension_extension_over_days: int | None = Field(default=None, ge=0)
    suspension_extension_total_days: int | None = Field(default=None, ge=1)
    minimum_by_group: dict[str, TimeSeries] = Field(default_factory=dict)
    level_groups: dict[str, str] = Field(default_factory=dict)
    midpoint_month_second: bool = False
    valuation_months: int | None = Field(default=None, ge=1)
    qualified_sickness: bool = False
    excluded_elements: tuple[str, ...] = ()
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _check(self) -> Self:
        _validate_destination_levels(self.destination_levels)
        _validate_extension(
            self.suspension_extension_over_days,
            self.suspension_extension_total_days,
            self.training_months,
        )
        _validate_groups(self)
        halves = [p.half for p in self.periods]
        if any(h is not None for h in halves):
            if halves != [1, 2]:
                msg = "a track by halves has the periods of half 1 and half 2"
                raise ValueError(msg)
            return self
        _validate_period_sequence(self.periods)
        _validate_valuation(self)
        return self


def _validate_valuation(track: ApprenticeshipUnderClassification) -> None:
    until = track.periods[0].months_until
    month = track.valuation_months
    if month is not None and (until is None or month >= until):
        msg = "valuation_months must fall in the first of two or more periods"
        raise ValueError(msg)


def _validate_groups(track: ApprenticeshipUnderClassification) -> None:
    groups = set(track.level_groups.values())
    if bool(groups) != bool(track.minimum_by_group) or not groups <= set(
        track.minimum_by_group
    ):
        msg = "level_groups must name the groups of minimum_by_group, and only them"
        raise ValueError(msg)
    missing = set(track.destination_levels) - set(track.level_groups)
    if groups and missing:
        msg = f"level_groups lacks the destination levels {sorted(missing)}"
        raise ValueError(msg)


#: Discriminated union of all supported apprenticeship track types.
ApprenticeshipTrack = Annotated[
    ApprenticeshipPercentage | ApprenticeshipUnderClassification,
    Field(discriminator="type"),
]
