"""The file hash a ruleset assurance reports."""

from __future__ import annotations

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.provenance.ruleset.assurance.models import (
    RulesetAssurance,
    RulesetKind,
)
from italian_payroll_engine.types import present


def test_the_hash_is_the_one_of_the_file_read() -> None:
    """The sha256 of the identity of the ruleset."""
    identity = present(load_ccnl("commercio-confcommercio").ruleset)
    assurance = RulesetAssurance.without_tier(identity, next(iter(RulesetKind)))

    assert assurance.source_hash == identity.source_hash
    assert len(assurance.source_hash) == 64
