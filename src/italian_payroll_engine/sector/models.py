"""YearRulesRaw and YearRules — aggregate tax parameter models for a fiscal year."""

from __future__ import annotations

from typing import Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from italian_payroll_engine.agreement.facade import TaxSector
from italian_payroll_engine.contribution.domestic.models import DomesticInpsRates
from italian_payroll_engine.contribution.headcount.models import (
    ApprenticeRawRates,
    InpsRawRates,
)
from italian_payroll_engine.contribution.inail.models import SectorInail
from italian_payroll_engine.contribution.rate.models import ApprenticeRates, InpsRates
from italian_payroll_engine.employment.category.models import WorkerCategory
from italian_payroll_engine.irpef.models import (
    IrpefBracket,
    SterilizzazioneDetrazioniRules,
    WorkDeductionRules,
)
from italian_payroll_engine.pension_fund.models import ComplementaryPensionRules
from italian_payroll_engine.provenance.ruleset.models import RulesetIdentity
from italian_payroll_engine.provenance.source.extraction.models import ExtractionTrace
from italian_payroll_engine.provenance.source.models import SourceDocument
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.severance.models import TfrRules
from italian_payroll_engine.severance.revaluation.models import TfrRevaluationRules
from italian_payroll_engine.severance.settlement.models import TfrSettlementRules
from italian_payroll_engine.tax_credit.models import (
    SommaEsenteRules,
    TrattamentoIntegrativoRules,
    UlterioreDetrazioneRules,
)
from italian_payroll_engine.types import PercentageRate


class YearRulesRaw(BaseModel):
    """Full deserialization model for a sector/<year>/<sector>.json file.

    Either ``inps`` + ``apprentice`` (standard percentage model) or
    ``domestic_contributions`` (flat per-hour domestic model) must be present.
    Both combinations are validated by ``_check_contribution_model``.

    Blocks that are objects carry their own ``provenance``.  The IRPEF
    brackets (a list) and the fixed-term addizionale (a scalar) cannot hold
    a field, so their provenance sits in the sibling
    ``irpef_brackets_provenance`` and ``fixed_term_additional_rate_provenance``.

    The NASpI surcharge of fixed-term contracts (L. 92/2012 art. 2 c. 28) is
    three scalars under one record: ``fixed_term_additional_rate``, the
    ``fixed_term_renewal_increment`` added at each renewal, and the
    ``fixed_term_exempt_categories`` of the sector the article does not
    apply to (c. 3: operai agricoli).

    The somma esente is not a field: it is statutory and the same for
    every sector, so it lives in its own year file (``somma-esente-<year>``).
    """

    model_config = ConfigDict(extra="forbid")

    year: int
    sector: TaxSector
    ruleset: RulesetIdentity | None = None
    irpef_brackets: list[IrpefBracket]
    irpef_brackets_provenance: RuleProvenance | None = None
    fixed_term_additional_rate: PercentageRate
    fixed_term_renewal_increment: PercentageRate
    fixed_term_exempt_categories: frozenset[WorkerCategory] = frozenset()
    fixed_term_additional_rate_provenance: RuleProvenance | None = None
    inps: InpsRawRates | None = None
    apprentice: ApprenticeRawRates | None = None
    domestic_contributions: DomesticInpsRates | None = None
    inail: SectorInail | None = None
    tfr: TfrRules
    trattamento_integrativo: TrattamentoIntegrativoRules | None = None
    ulteriore_detrazione: UlterioreDetrazioneRules | None = None
    sterilizzazione_detrazioni: SterilizzazioneDetrazioniRules | None = None
    complementary_pension: ComplementaryPensionRules | None = None
    notes: list[str] = Field(default_factory=list)
    sources: list[SourceDocument] = Field(default_factory=list)
    extraction: ExtractionTrace | None = None
    inps_sources: list[SourceDocument] = Field(default_factory=list)
    inps_extraction: ExtractionTrace | None = None

    @model_validator(mode="after")
    def _check_contribution_model(self) -> Self:
        has_inps = self.inps is not None
        has_apprentice = self.apprentice is not None
        has_domestic = self.domestic_contributions is not None
        if has_inps != has_apprentice:
            msg = (
                "'inps' and 'apprentice' must both be present "
                "(standard model) or both absent; "
                "found one without the other"
            )
            raise ValueError(msg)
        has_standard = has_inps
        if not has_standard and not has_domestic:
            msg = (
                "tax file must contain either 'inps' + 'apprentice' "
                "(standard model) or 'domestic_contributions' (domestic model)"
            )
            raise ValueError(msg)
        if has_standard and has_domestic:
            msg = (
                "tax file must not mix 'inps'+'apprentice' (standard model) "
                "with 'domestic_contributions' (domestic model): "
                "the two contribution models are mutually exclusive"
            )
            raise ValueError(msg)
        return self


class YearRules(BaseModel):
    """All statutory tax and contribution parameters for a single fiscal year.

    ``inps`` and ``apprentice`` are set for standard sectors; ``None`` for
    domestic sectors where ``domestic_contributions`` carries the flat-rate
    table instead.  Exactly one contribution model is present (enforced by
    the loader, which mirrors ``YearRulesRaw._check_contribution_model``).
    ``tfr_revaluation`` holds the revaluation of the TFR fund at 31
    December of the year, ``None`` when the bundle has no rules for it;
    ``tfr_settlement`` the separate taxation of the TFR paid on a
    termination in the year, ``None`` likewise.
    ``somma_esente`` comes from the year file shared by every sector and
    carries the identity of that file.  ``sector`` is the INPS sector of the
    files, which selects how INPS charges the contribution; ``None`` for
    rules built outside the loader.
    """

    model_config = ConfigDict(extra="forbid", frozen=True)

    year: int
    sector: TaxSector | None = None
    ruleset: RulesetIdentity | None = None
    inps_ruleset: RulesetIdentity | None = None
    irpef_brackets: tuple[IrpefBracket, ...]
    irpef_brackets_provenance: RuleProvenance | None = None
    fixed_term_additional_rate: PercentageRate
    fixed_term_renewal_increment: PercentageRate
    fixed_term_exempt_categories: frozenset[WorkerCategory] = frozenset()
    fixed_term_additional_rate_provenance: RuleProvenance | None = None
    inps: InpsRates | None = None
    apprentice: ApprenticeRates | None = None
    domestic_contributions: DomesticInpsRates | None = None
    inail: SectorInail | None = None
    tfr: TfrRules
    tfr_revaluation: TfrRevaluationRules | None = None
    tfr_settlement: TfrSettlementRules | None = None
    trattamento_integrativo: TrattamentoIntegrativoRules | None = None
    ulteriore_detrazione: UlterioreDetrazioneRules | None = None
    somma_esente: SommaEsenteRules | None = None
    sterilizzazione_detrazioni: SterilizzazioneDetrazioniRules | None = None
    work_deduction: WorkDeductionRules
    complementary_pension: ComplementaryPensionRules | None = None
    notes: tuple[str, ...] = ()
    sources: tuple[SourceDocument, ...] = ()
    extraction: ExtractionTrace | None = None
    inps_sources: tuple[SourceDocument, ...] = ()
    inps_extraction: ExtractionTrace | None = None

    @model_validator(mode="after")
    def _validate_sequences(self) -> Self:
        self._check_irpef_brackets()
        self._check_contribution_model()
        return self

    def _check_contribution_model(self) -> None:
        has_inps = self.inps is not None
        has_apprentice = self.apprentice is not None
        has_domestic = self.domestic_contributions is not None
        if has_inps != has_apprentice:
            msg = (
                "'inps' and 'apprentice' must both be present "
                "(standard model) or both absent; "
                "found one without the other"
            )
            raise ValueError(msg)
        has_standard = has_inps
        if not has_standard and not has_domestic:
            msg = (
                "YearRules must contain either 'inps' + 'apprentice' "
                "(standard model) or 'domestic_contributions' (domestic model)"
            )
            raise ValueError(msg)
        if has_standard and has_domestic:
            msg = (
                "YearRules must not mix standard model ('inps'+'apprentice') "
                "with 'domestic_contributions': mutually exclusive"
            )
            raise ValueError(msg)

    def _check_irpef_brackets(self) -> None:
        brackets = self.irpef_brackets
        if not brackets:
            msg = "irpef_brackets must not be empty"
            raise ValueError(msg)
        for i, b in enumerate(brackets[:-1]):
            if b.up_to is None:
                msg = (
                    f"only the last irpef_bracket may have up_to=None "
                    f"(bracket {i} is not the last)"
                )
                raise ValueError(msg)
            next_b = brackets[i + 1]
            if next_b.up_to is not None and next_b.up_to <= b.up_to:
                msg = (
                    f"irpef_brackets must have strictly ascending up_to: "
                    f"bracket {i} up_to={b.up_to} >= "
                    f"bracket {i + 1} up_to={next_b.up_to}"
                )
                raise ValueError(msg)
        if brackets[-1].up_to is not None:
            msg = (
                "last irpef_bracket must be unbounded (up_to=None), "
                f"got up_to={brackets[-1].up_to}"
            )
            raise ValueError(msg)
