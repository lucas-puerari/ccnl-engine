"""Promotion repricing and tier definitions for seniority increments."""

from collections.abc import Mapping
from datetime import date
from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.types import FrozenDict


class PromotionRepricing(BaseModel):
    """When the increments matured before a promotion take the new amounts.

    Attributes:
        at_next_increment: ``True`` when the CCNL reprices them at the new
            level only when the next increment matures (Turismo art. 158
            c. 6, FIPE art. 182 c. 5); ``False`` when they take the new
            amounts from the promotion (Federmeccanica art. 6: "il cui valore
            sarà ragguagliato agli importi previsti per la categoria di
            arrivo").
        kept_fixed: ``True`` when the increments matured before the
            promotion keep the amounts of the level of origin for good and
            only the later ones take the new amounts (Noleggio autobus art.
            47 c. 5: "mantiene l'importo in cifra fissa degli aumenti
            maturati nel livello di provenienza").
        up_to_maximum: ``True`` when the amount kept counts as a number of
            increments of the new level, fractions included: the later ones
            add up to the maximum count at the new amount, the last one in
            part (Autoscuole art. 17 c. 5: "sarà diviso per il valore dello
            scatto corrispondente al nuovo livello").
        categories: Categories the clause is written for (Multiservizi art.
            22: the sentence is among the scatti of the impiegati, the operai
            have the fixed quota of their level); the others take the new
            amounts from the promotion.  ``None`` for every worker.
        full_restarts_cadence: ``True`` when a worker who had the maximum
            count on the promotion matures the part left a cadence after the
            promotion, not on the anniversary of the service (Unionchimica
            art. 29, nota a verbale: "matureranno la frazione di scatto
            residua trascorsi 24 mesi dal passaggio di parametro").
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    at_next_increment: bool
    kept_fixed: bool = False
    # Reprice all prior steps at the new level's current amount on promotion.
    at_current_rate: bool = False
    up_to_maximum: bool = False
    categories: frozenset[WorkerCategory] | None = None
    full_restarts_cadence: bool = False
    provenance: RuleProvenance

    @model_validator(mode="after")
    def _check_maximum(self) -> Self:
        if self.up_to_maximum and not self.kept_fixed:
            msg = "up_to_maximum counts the increments kept_fixed keeps"
            raise ValueError(msg)
        if self.full_restarts_cadence and not self.up_to_maximum:
            msg = "full_restarts_cadence matures the part up_to_maximum leaves"
            raise ValueError(msg)
        return self

    def keeps_matured(self, category: WorkerCategory | None) -> bool:
        """Return whether a promotion leaves the matured increments as they are.

        Returns:
            ``True`` when they are repriced only at the next increment or kept
            for good, for a worker of ``category``; ``False`` for a category
            the clause is not written for.
        """
        if self.categories is not None and category not in self.categories:
            return False
        return self.at_next_increment or self.kept_fixed


class RaisedMaximum(BaseModel):
    """A maximum count a renewal raised, for the increments priced as they mature.

    Portieri art. 125 c. 1: "n. 8 scatti triennali di anzianità. Dal 1° gennaio
    2004 il numero [...] è elevato a 12"; c. 10: "In ogni caso la decorrenza del
    9° scatto non potrà essere antecedente il 1° gennaio 2004".

    Attributes:
        previous_count: The maximum before the renewal.
        raised_on: First day a later increment can start.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    previous_count: int = Field(gt=0)
    raised_on: date


class HeldSteps(BaseModel):
    """Increments that keep the old table until a length of service.

    Legno arredamento art. 40 (renewal of 2026, PDF pp. 35-36): "Gli aumenti
    periodici maturati fino alla data del 31/12/2026 verranno aggiornati ai nuovi
    valori allo scadere del 6° biennio di anzianità di servizio".

    Attributes:
        matured_until: Last day an increment that keeps its amount matured.
        until_months: Months of service from which the table of the run prices
            every increment.
        provenance: Source of the clause.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    matured_until: date
    until_months: int = Field(gt=0)
    provenance: RuleProvenance


class SeniorityTier(BaseModel):
    """One cadence tier in a multi-tier seniority ladder (*scatti di anzianità*).

    When a contract uses a single cadence throughout (e.g. 10 biennial scatti)
    use the flat ``cadence_months``/``maximum_count``/``amount_by_level`` fields
    on :class:`SeniorityIncrements` instead.

    When the cadence changes after a certain number of increments (e.g. 6
    biennial, then 1 dodecennial, then 3 quadrennial), populate
    ``SeniorityIncrements.tiers`` and leave ``amount_by_level`` empty.
    Tiers are consumed in order: the engine exhausts tier 1's full capacity
    (``cadence_months * maximum_count`` service months) before advancing to tier 2.

    ``amount_by_level`` is a read-only mapping; it is frozen after construction.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    cadence_months: int = Field(gt=0)
    maximum_count: int = Field(gt=0)
    amount_by_level: Mapping[str, TimeSeries]
    provenance: RuleProvenance | None = None

    @model_validator(mode="after")
    def _freeze_dicts(self) -> Self:
        object.__setattr__(  # noqa: PLC2801
            self, "amount_by_level", FrozenDict(self.amount_by_level)
        )
        return self
