"""A public end-of-service regime is not for private employment."""

from __future__ import annotations

from dataclasses import replace

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.fact.inputs import PublicEndOfService
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.severance.public.regime.rules import with_public_regime
from tests.unit.italian_payroll_engine.severance.builders import settlement_context


def test_a_private_employment_states_no_public_regime() -> None:
    """Refused by field; without it the request stands as it is."""
    request = settlement_context().request
    meta = load_ccnl("turismo-federalberghi").meta

    assert with_public_regime(request, meta) == (request, None)
    with pytest.raises(InvalidInputError, match="public administrations") as refused:
        with_public_regime(
            replace(request, public_end_of_service=PublicEndOfService.TFS), meta
        )
    assert refused.value.field == "Employment.public_end_of_service"
    assert refused.value.feature == "inps_employee"
