"""The Fondo Tesoreria does not cover some employments (L. 296/2006 c. 756)."""

from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.employer.inputs import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.period.context.request.services import build_context
from italian_payroll_engine.period.requests import PeriodCalculationRequest
from italian_payroll_engine.period.services import bundled_policies, bundled_repository
from italian_payroll_engine.run.types import PeriodId
from italian_payroll_engine.severance.provision.services import tfr_treasury_fund

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext


def _context(stated: bool | None, *, home_worker: bool = False) -> RunContext:
    request = PeriodCalculationRequest(
        period_id=PeriodId(2026, 3),
        payment_date=date(2026, 3, 27),
        ccnl_id=(
            "comunicazione-artigianato-confartigianato"
            if home_worker
            else "lavoro-domestico-convivente"
        ),
        level_code="4" if home_worker else "A",
        employer=EmployerProfile(headcount=Headcount(1)),
        roles=frozenset({"lavorante_a_domicilio"}) if home_worker else None,
        tfr_treasury_fund=stated,
    )
    return build_context(request, bundled_repository(), bundled_policies())


@pytest.mark.parametrize("stated", [None, False])
def test_an_excluded_employment_keeps_its_tfr(stated: bool | None) -> None:
    """Nothing goes to the Fondo, stated or not."""
    assert tfr_treasury_fund(_context(stated)) is False


@pytest.mark.parametrize(
    ("home_worker", "excluded", "reason"),
    [
        (False, "the ", "domestic employers and public administrations are excluded"),
        (True, "home workers:", "the UniEmens document excludes them"),
    ],
)
def test_routing_an_excluded_employment_to_the_fondo_is_refused(
    *, home_worker: bool, excluded: str, reason: str
) -> None:
    """A TFR input error names the exclusion and its reason."""
    match = f"does not cover {excluded}"
    with pytest.raises(InvalidInputError, match=match) as refused:
        tfr_treasury_fund(_context(True, home_worker=home_worker))

    assert refused.value.field == "Employment.tfr_treasury_fund"
    assert refused.value.feature == "tfr"
    assert reason in str(refused.value)
    if home_worker:
        assert str(refused.value).endswith(f"{excluded} {reason}")
