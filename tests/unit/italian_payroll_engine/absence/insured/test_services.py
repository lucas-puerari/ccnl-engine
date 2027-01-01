"""Selection of the insured rules for a real employment request."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal

import pytest

from italian_payroll_engine.absence.insured.services import insured_terms
from italian_payroll_engine.inputs import FixedTerm, Permanent
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.types import present
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


@pytest.mark.parametrize("fixed", [False, True])
def test_fixed_term_farm_worker_selects_the_conventional_wage_injury_rule(
    *, fixed: bool
) -> None:
    """Cooperative Agricoltura art. 63 has a separate 80% floor for fixed terms."""
    req = replace(
        _req(3, slug="cooperative-consorzi-agricoli", level="4"),
        roles=frozenset({"operaio_agricolo"}),
        contract_type=FixedTerm(renewals=0) if fixed else Permanent(),
    )
    terms = insured_terms(build_context(req, bundled_repository(), bundled_policies()))
    rules = present(present(terms.rules).injury)
    assert rules.conventional_wage is fixed
    if fixed:
        (band,) = rules.integration_bands
        assert (band.day_from, band.rate) == (4, Decimal(".80"))
