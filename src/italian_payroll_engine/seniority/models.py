"""Seniority increment models for CCNL contracts."""

from __future__ import annotations

from collections.abc import Mapping
from datetime import date
from decimal import Decimal
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.extra_month.schedule.models import ExtraMonthKind
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.seniority.age.models import SeniorityAge
from italian_payroll_engine.seniority.cadence.models import CadenceChange
from italian_payroll_engine.seniority.cohort.apprentice.models import ApprenticeCohort
from italian_payroll_engine.seniority.cohort.models import FrozenCohort, InServiceCohort
from italian_payroll_engine.seniority.definitions.models import (
    HeldSteps,
    PromotionRepricing,
    RaisedMaximum,
    SeniorityTier,
)
from italian_payroll_engine.seniority.freeze.models import SeniorityFreeze
from italian_payroll_engine.seniority.maturation.models import JanuaryCycle
from italian_payroll_engine.seniority.validators import (
    check_cadence_change,
    check_flat_constraints,
    check_former_training,
    check_tiered_constraints,
)
from italian_payroll_engine.types import FrozenDict

__all__ = ["PromotionRepricing", "SeniorityIncrements", "SeniorityTier"]


class MaxedBonus(BaseModel):
    """Raise of the last increment of staff at the maximum on a day.

    Attributes:
        cutoff: Last day of a month: the maximum counts when it was paid in
            that month.  An increment first paid later already has the new
            amount and takes no raise.
        amount: Monthly raise in EUR, full time, once.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)
    cutoff: date
    amount: Decimal = Field(ge=0)


type StepTiming = (
    Literal["next_month", "same_month", "half_month", "maturation_day"]
    | Annotated[int, Field(ge=1, le=27)]
)


class StepStart(BaseModel):
    """Month when a step first pays, optionally by worker category.

    An integer requires strictly more than that many days left in the
    maturation month; otherwise the step pays from the next month.
    ``half_month`` pays a step from the 16th if it matures by the 15th;
    ``maturation_day`` starts on the anniversary itself.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    default: StepTiming = "next_month"
    by_category: Mapping[WorkerCategory, StepTiming] = Field(default_factory=dict)

    @model_validator(mode="after")
    def _freeze_categories(self) -> Self:
        object.__setattr__(self, "by_category", FrozenDict(self.by_category))  # noqa: PLC2801
        return self

    def for_category(self, category: WorkerCategory | None) -> StepTiming:
        """Select the step timing of the worker.

        Returns:
            The category override, if stated and known, otherwise the default.
        """
        stated = (t for c, t in self.by_category.items() if c == category)
        return next(stated, self.default)


class SeniorityIncrements(BaseModel):
    """Seniority increment (*scatti di anzianità*) rules for a CCNL.

    **Flat mode** (default): set ``cadence_months``, ``maximum_count``, and
    ``amount_by_level``. All increments share the same cadence and per-scatto
    amount. ``first_cadence_months`` and the ``*_by_level`` overrides refine
    the flat behaviour per level.

    **Tiered mode**: set ``tiers`` to a non-empty list of
    :class:`SeniorityTier` entries and leave ``amount_by_level`` empty.
    ``cadence_months`` and ``maximum_count`` remain required for schema
    compatibility but are ignored at runtime (the tier definitions take
    precedence). ``first_cadence_months`` and ``first_cadence_months_by_level``
    are also ignored in tiered mode; the first tier's ``cadence_months`` acts
    as the first cadence.

    ``permanent_only`` excludes fixed-term workers from these increments;
    apprentices retain their separate accrual policy.

    ``amount_by_level_by_role`` overrides the level amount for a worker
    holding a named professional profile; an unstated role uses the level
    amount provisionally when increments can be paid.

    ``apprentice_amount`` is the increment (if any) accrued during an
    apprenticeship, replacing the level amount; ``apprentice_cohort`` the
    one of the apprentices hired by its day. Workers of an
    ``excluded_categories`` category accrue no increment (e.g. operai edili,
    who receive APE through the Cassa Edile instead).
    ``excluded_from_extra_months`` lists the extra months the increments do
    not enter (Pubblici Esercizi FIPE art. 184: the quattordicesima is due
    "esclusi [...] gli scatti di anzianità maturati").
    ``on_promotion`` states when the increments matured before a promotion
    take the amounts of the new level; ``None`` reprices them at once.
    ``counted_from_age`` counts the service only after an age; ``freezes``
    leave periods out of it (Bancari ABI art. 103 c. 3); ``hired_until``
    keeps the increments to the staff in service on that day (CED art. 166).
    ``counted_from_by_level`` counts no service before a day set by level
    (Portieri art. 129), but what the caller states as already recognised.
    ``cadence_change`` keeps an older cadence for the increments matured
    before a date and the one in progress on its eve (Turismo
    Confesercenti from 1 January 2018), flat mode only.
    ``in_service_cohort`` raises the maximum of the staff in service on a day
    (BCC artt. 101, 113: 12 instead of 8).
    ``frozen_cohort`` names the staff whose old increments keep an amount only
    the payslip shows (Terme art. 36, in service on 31 December 1979).
    ``apprentice_counted_from`` starts the service of the apprentices on a day:
    the months of training before it mature none (Pulizia artigianato art. 58
    point 7-bis: "decorre da pari data"; art. 39: "esclusi gli apprendisti");
    ``former_training_excluded`` leaves out a training over by then too
    (Comunicazione art. 36: "ad esclusione degli aumenti periodici").
    ``apprentice_level_amount`` pays an apprentice the amounts of the level
    he is classified at (Autoscuole: "nelle misure previste dal livello di
    appartenenza") instead of ``apprentice_amount``;
    ``apprentice_pct_scaled`` reduces them by the apprenticeship percentage
    (Calzaturiero art. 23: "commisurati alle stesse percentuali del minimo").
    ``apprenticeship_credit_share`` credits that fraction of a completed
    apprenticeship to the increments after the worker is kept on; it does
    not award increments during the apprenticeship. The caller supplies the
    past duration separately from subsequent recognised service.
    ``apprenticeship_credit_excluded_months`` leaves that many initial
    training months out of the duration before applying the share.
    ``counted_after`` leaves out of the increments the first months of service
    of who holds a role (Logistica art. 4 bis c. 3: a hire of a plan agreed
    with the unions matures them "a decorrere dal 4° anno di assunzione").
    ``step_start`` selects the start month of a matured step, not the clock
    of other service-based benefits.
    ``hire_month_rounding_from`` starts the salary-class step clock on the
    first of the hiring month for days 1 to 15, or the next month for later
    hires. Hires before the stated date retain their original clock.
    ``effective_from='next_january'`` pays steps earned through 31 December
    only from the following January, after any caller-stated step adjustment.
    A ``january_cycle`` instead credits months at a shared boundary every
    ``cadence_months``, paying a fractional first award. ``legacy_cycle``
    replaces that schedule for employers in the stated legacy section.
    ``requires_step_assessment`` requires a declared assessment for paid
    steps; silence keeps the eligible step with a non-blocking notice.
    ``priced_at_maturation`` prices each increment at the amount in force in
    the month it started to be paid, kept at later renewals (Multiservizi
    art. 22: "calcolata sulla retribuzione tabellare del livello di
    appartenenza in vigore al momento della maturazione dello scatto"); an
    increment matured before the series starts takes its first amount.
    ``held_steps`` keeps the amount of those matured by a day until a length of
    service; the others have the table of the run.
    ``raised_maximum`` keeps the increments past an older maximum from starting,
    and so from taking an amount, before the day it was raised.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    cadence_months: int = Field(gt=0)
    maximum_count: int = Field(ge=0)
    permanent_only: bool = False
    amount_by_level: Mapping[str, TimeSeries]
    amount_by_level_by_role: Mapping[str, Mapping[str, TimeSeries]] = Field(
        default_factory=dict
    )
    tiers: tuple[SeniorityTier, ...] = Field(default=())
    restart_on_promotion: frozenset[str] = frozenset()
    promotion_restart_hired_after: date | None = None
    first_cadence_months: int | None = Field(default=None, gt=0)
    first_cadence_months_by_level: Mapping[str, int] = Field(default_factory=dict)
    maximum_count_by_level: Mapping[str, int] = Field(default_factory=dict)
    apprentice_amount: TimeSeries | None = None
    apprentice_cohort: ApprenticeCohort | None = None
    apprentice_counted_from: date | None = None
    former_training_excluded: bool = False
    excluded_categories: tuple[WorkerCategory, ...] = Field(default=())
    excluded_from_extra_months: tuple[ExtraMonthKind, ...] = Field(default=())
    amount_by_level_by_category: Mapping[WorkerCategory, Mapping[str, TimeSeries]] = (
        Field(default_factory=dict)
    )
    maximum_count_by_category: Mapping[WorkerCategory, int] = Field(
        default_factory=dict
    )
    first_cadence_months_by_category: Mapping[WorkerCategory, int] = Field(
        default_factory=dict
    )
    on_promotion: PromotionRepricing | None = None
    counted_from_age: SeniorityAge | None = None
    freezes: tuple[SeniorityFreeze, ...] = ()
    counted_from_by_level: Mapping[str, date] = Field(default_factory=dict)
    cadence_change: CadenceChange | None = None
    hired_until: date | None = None
    in_service_cohort: InServiceCohort | None = None
    frozen_cohort: FrozenCohort | None = None
    apprentice_level_amount: bool = False
    apprentice_pct_scaled: bool = False
    apprenticeship_credit_share: Decimal | None = Field(default=None, ge=0, le=1)
    apprenticeship_credit_excluded_months: int = Field(default=0, ge=0)
    counted_after: Mapping[str, int] = Field(default_factory=dict)
    step_start: StepStart = Field(default_factory=StepStart)
    hire_month_rounding_from: date | None = None
    effective_from: Literal["next_january"] | None = None
    january_cycle: JanuaryCycle | None = None
    legacy_cycle: JanuaryCycle | None = None
    requires_step_assessment: bool = False
    priced_at_maturation: bool = False
    raised_maximum: RaisedMaximum | None = None
    held_steps: HeldSteps | None = None
    maxed_bonus: MaxedBonus | None = None
    provenance: RuleProvenance | None = None

    def requires_category(self, level_code: str) -> bool:
        """Return whether increments for ``level_code`` exist only per category.

        True when some category carries an amount for the level and there is
        no category-independent amount to fall back on: without the worker
        category the increment cannot be priced.

        Returns:
            Whether a worker category is needed to resolve the increment.
        """
        return level_code not in self.amount_by_level and any(
            level_code in amounts
            for amounts in self.amount_by_level_by_category.values()
        )

    @model_validator(mode="after")
    def _check_cadence(self) -> Self:
        if self.tiers:
            check_tiered_constraints(self)
        else:
            check_flat_constraints(self)
        if self.cadence_change is not None:
            check_cadence_change(self)
        if self.held_steps is not None and (
            self.tiers or self.january_cycle or self.priced_at_maturation
        ):
            msg = "held_steps needs flat increments priced on the table of the run"
            raise ValueError(msg)
        check_former_training(self)
        if (self.january_cycle is not None or self.legacy_cycle is not None) and (
            self.effective_from != "next_january" or self.cadence_months % 12
        ):
            msg = "january_cycle needs next_january and a cadence in whole years"
            raise ValueError(msg)
        return self

    @model_validator(mode="after")
    def _freeze_dicts(self) -> Self:
        object.__setattr__(  # noqa: PLC2801
            self, "amount_by_level", FrozenDict(self.amount_by_level)
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "amount_by_level_by_role",
            FrozenDict({
                role: FrozenDict(inner)
                for role, inner in self.amount_by_level_by_role.items()
            }),
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "first_cadence_months_by_level",
            FrozenDict(self.first_cadence_months_by_level),
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "maximum_count_by_level",
            FrozenDict(self.maximum_count_by_level),
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "amount_by_level_by_category",
            FrozenDict({
                cat: FrozenDict(inner)
                for cat, inner in self.amount_by_level_by_category.items()
            }),
        )
        object.__setattr__(  # noqa: PLC2801
            self, "counted_after", FrozenDict(self.counted_after)
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "maximum_count_by_category",
            FrozenDict(self.maximum_count_by_category),
        )
        object.__setattr__(  # noqa: PLC2801
            self,
            "first_cadence_months_by_category",
            FrozenDict(self.first_cadence_months_by_category),
        )
        return self
