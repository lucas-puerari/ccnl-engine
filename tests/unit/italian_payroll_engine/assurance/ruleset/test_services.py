"""Ruleset assurance selects identities actually read by the run."""

from dataclasses import replace
from datetime import date

import pytest

from italian_payroll_engine.assurance.rule_source.services import RuleSource
from italian_payroll_engine.assurance.ruleset.services import (
    PROVISIONAL_INPS_RULESET,
    PROVISIONAL_RULESET,
    _candidates,
    provisional_paths,
    run_rulesets,
)
from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.context.services import RunContext
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.provenance.ruleset.assurance.models import RulesetKind
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.surtax.models import SurtaxRules


def _context() -> RunContext:
    """Build a regular request for a bundled agreement.

    Returns:
        The normalized payroll context.
    """
    request = PeriodCalculationRequest(
        employer=EmployerProfile(headcount=Headcount(50)),
        period_id=PeriodId(year=2026, month=3),
        payment_date=date(2026, 3, 28),
        ccnl_id="metalmeccanico-federmeccanica",
        level_code="C3",
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize(
    ("tax", "inps", "expected"),
    [
        (True, True, frozenset({PROVISIONAL_RULESET, PROVISIONAL_INPS_RULESET})),
        (False, True, frozenset({PROVISIONAL_INPS_RULESET})),
        (True, None, frozenset({PROVISIONAL_RULESET})),
    ],
)
def test_only_provisional_identities_contribute_limitation_paths(
    tax: bool, inps: bool | None, expected: frozenset[str]
) -> None:
    """Each provisional identity contributes its own limitation."""
    ctx = _context()
    year = ctx.contract.year_rules
    assert year.ruleset is not None
    assert year.inps_ruleset is not None
    year = year.model_copy(
        update={
            "ruleset": year.ruleset.model_copy(update={"provisional": tax}),
            "inps_ruleset": (
                None
                if inps is None
                else year.inps_ruleset.model_copy(update={"provisional": inps})
            ),
        }
    )
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))
    assert provisional_paths(ctx) == expected


def test_rule_prefix_ends_at_first_colon_and_preserves_kind() -> None:
    """The tax source selects only its ruleset, alongside the unconditional CCNL."""
    ctx = _context()
    identity = ctx.contract.year_rules.ruleset
    ccnl = ctx.contract.ccnl.ruleset
    assert identity is not None
    assert ccnl is not None
    source = RuleSource(
        "irpef", f"{identity.id}:bracket:detail", ProvenanceStatus.VERIFIED
    )
    assert {r.id: r.kind for r in run_rulesets(ctx, [source])} == {
        ccnl.id: RulesetKind.CCNL,
        identity.id: RulesetKind.TAX,
    }


@pytest.mark.parametrize("loaded", [True, False])
def test_optional_year_rulesets_are_candidates_only_when_loaded(loaded: bool) -> None:
    """TFR revaluation and somma esente are optional candidates."""
    ctx = _context()
    year = ctx.contract.year_rules
    revaluation = year.tfr_revaluation
    somma = year.somma_esente
    assert revaluation is not None
    assert revaluation.ruleset is not None
    assert somma is not None
    assert somma.ruleset is not None
    if not loaded:
        year = year.model_copy(update={"tfr_revaluation": None, "somma_esente": None})
        ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))
    candidates = set(_candidates(ctx, frozenset()))
    assert ((RulesetKind.TAX, revaluation.ruleset) in candidates) is loaded
    assert ((RulesetKind.TAX, somma.ruleset) in candidates) is loaded


def test_termination_capability_selects_settlement() -> None:
    """Settlement identity is included when termination is executed."""
    ctx = _context()
    settlement = ctx.contract.year_rules.tfr_settlement
    assert settlement is not None
    assert settlement.ruleset is not None
    assert (RulesetKind.TAX, settlement.ruleset) in list(
        _candidates(ctx, frozenset({"termination_tfr"}))
    )


def test_settlement_without_termination_is_not_selected() -> None:
    """A settlement file alone does not mean termination read it."""
    ctx = _context()
    settlement = ctx.contract.year_rules.tfr_settlement
    assert settlement is not None
    assert settlement.ruleset is not None
    assert (RulesetKind.TAX, settlement.ruleset) not in list(
        _candidates(ctx, frozenset())
    )


def test_termination_without_settlement_has_no_settlement_candidate() -> None:
    """An absent optional settlement is safe even on termination."""
    ctx = _context()
    year = ctx.contract.year_rules.model_copy(update={"tfr_settlement": None})
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))
    assert all(
        identity is not None
        for _, identity in _candidates(ctx, frozenset({"termination_tfr"}))
    )


def test_family_capability_selects_family_ruleset() -> None:
    """Family deductions read their own ruleset."""
    ctx = _context()
    identity = ctx.repo.load_family_deduction_rules(ctx.fiscal_year).ruleset
    assert identity is not None
    assert (RulesetKind.TAX, identity) in list(
        _candidates(ctx, frozenset({"family_deductions"}))
    )


def test_surtax_capability_selects_regional_ruleset() -> None:
    """Regional surtax reads its regional ruleset."""
    ctx = _context()
    rules = ctx.repo.load_surtax_rules(ctx.fiscal_year)
    assert rules is not None
    assert rules.regional_ruleset is not None
    assert (RulesetKind.SURTAX, rules.regional_ruleset) in list(
        _candidates(ctx, frozenset({"addizionale_regionale"}))
    )


class _UnavailableSurtaxRepository(BundledKnowledgeRepository):
    """Repository with an unavailable optional surtax data source."""

    def load_surtax_rules(self, year: int) -> SurtaxRules:
        """Raise when unavailable.

        Raises:
            FileNotFoundError: The data source is unavailable.
        """
        msg = "surtax data unavailable"
        raise FileNotFoundError(msg)


def test_unrelated_capability_does_not_require_surtax_data() -> None:
    """A run without surtax can use a repository lacking surtax data."""
    ctx = replace(_context(), repo=_UnavailableSurtaxRepository())
    identity = ctx.contract.year_rules.ruleset
    assert identity is not None
    source = RuleSource("irpef", f"{identity.id}:bracket", ProvenanceStatus.VERIFIED)
    assert identity.id in {r.id for r in run_rulesets(ctx, [source])}


def test_agreement_without_identity_lists_only_the_other_rulesets() -> None:
    """A CCNL with no ruleset identity leaves the tax one alone."""
    ctx = _context()
    ccnl = ctx.contract.ccnl.model_copy(update={"ruleset": None})
    ctx = replace(ctx, contract=replace(ctx.contract, ccnl=ccnl))
    identity = ctx.contract.year_rules.ruleset
    assert identity is not None
    source = RuleSource("irpef", f"{identity.id}:bracket", ProvenanceStatus.VERIFIED)
    assert [(r.id, r.kind) for r in run_rulesets(ctx, [source])] == [
        (identity.id, RulesetKind.TAX)
    ]
