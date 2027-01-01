"""Remediation retains an unknown missing fact's name."""

from __future__ import annotations

from italian_payroll_engine.assurance.blocker.rules import blocker
from italian_payroll_engine.assurance.models import BlockerCode


def test_missing_fact_without_public_mapping_uses_detail() -> None:
    """An unmapped fact is still named in the request instruction."""
    result = blocker(BlockerCode.MISSING_FACT, None, "unmapped_fact")

    assert result.remediation == "supply unmapped_fact in the request"
