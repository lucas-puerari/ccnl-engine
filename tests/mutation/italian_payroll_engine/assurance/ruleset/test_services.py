"""Ruleset assurance selects identities actually read by the run."""

from dataclasses import replace

from italian_payroll_engine.assurance.rule_source.services import RuleSource
from italian_payroll_engine.assurance.ruleset.services import (
    PROVISIONAL_INPS_RULESET,
    PROVISIONAL_RULESET,
    _candidates,
    provisional_paths,
    run_rulesets,
)
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from italian_payroll_engine.provenance.ruleset.assurance.models import RulesetKind
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.surtax.models import SurtaxRules
from tests.mutation.italian_payroll_engine.capability.rule.test_services import _context


def test_provisional_tax_and_inps_have_separate_paths() -> None:
    """Both provisional identities contribute their own limitation."""
    ctx = _context()
    year = ctx.contract.year_rules
    assert year.ruleset is not None
    assert year.inps_ruleset is not None
    year = year.model_copy(
        update={
            "ruleset": year.ruleset.model_copy(update={"provisional": True}),
            "inps_ruleset": year.inps_ruleset.model_copy(update={"provisional": True}),
        }
    )
    ctx = replace(ctx, contract=replace(ctx.contract, year_rules=year))
    assert provisional_paths(ctx) == frozenset({
        PROVISIONAL_RULESET,
        PROVISIONAL_INPS_RULESET,
    })


def test_rule_prefix_ends_at_first_colon_and_preserves_kind() -> None:
    """A path containing a colon still identifies its tax ruleset."""
    ctx = _context()
    identity = ctx.contract.year_rules.ruleset
    assert identity is not None
    source = RuleSource(
        "irpef", f"{identity.id}:bracket:detail", ProvenanceStatus.VERIFIED
    )
    results = {r.id: r for r in run_rulesets(ctx, [source])}
    assert results[identity.id].kind is RulesetKind.TAX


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
