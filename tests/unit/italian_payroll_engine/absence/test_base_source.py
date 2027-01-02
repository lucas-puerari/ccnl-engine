"""The source of the pay an absence divides, apart from the one of the rule."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.models import AbsenceRules
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance


def test_the_source_of_the_base_needs_the_base() -> None:
    """A source without the choice it explains is refused; an empty choice is one."""
    source = RuleProvenance.model_validate({"status": "missing"})
    stated = AbsenceRules(base_excluded=(), base_excluded_provenance=source)
    assert stated.base_excluded_provenance == source
    with pytest.raises(ValidationError, match="needs base_excluded"):
        AbsenceRules(base_excluded_provenance=source)
