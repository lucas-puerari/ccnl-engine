"""The region of the domicilio fiscale, from the comune when the run states none.

The comune names its province and the province its region: Alghero (A192)
is in Sassari, Sardinia (IT-88); Trento (L378) is IT-TN.  A stated region is
kept as it is, even when the comune names another one, and an unknown comune
names no region.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.period.input.services import period_request
from italian_payroll_engine.period.services import bundled_repository
from italian_payroll_engine.surtax.jurisdiction.services import with_domicile_region
from tests.knowledge.italian_payroll_engine.builders_configuration import (
    RESIDENT_ALGHERO,
    commercio_l4,
    period,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.requests import PeriodCalculationRequest
    from italian_payroll_engine.surtax.models import SurtaxRules


def _request(regione: str | None, comune: str | None) -> PeriodCalculationRequest:
    """Return the request of January 2026 of a Commercio level 4 resident.

    Returns:
        The period request, with the given region and comune.
    """
    facts = replace(RESIDENT_ALGHERO, regione=regione, comune_belfiore=comune)
    return period_request(period(commercio_l4(), 1, facts=facts))


@pytest.mark.parametrize(
    ("comune", "regione"),
    [("A192", "IT-88"), ("L378", "IT-TN")],
    ids=["alghero", "trento"],
)
def test_the_comune_names_the_region_when_none_is_stated(
    comune: str, regione: str
) -> None:
    """The province of the comune gives its region; the rest of the request is kept."""
    request = _request(None, comune)
    derived = with_domicile_region(request, bundled_repository())
    assert derived.regione == regione
    assert derived == replace(request, regione=regione)


def test_missing_payment_year_table_uses_the_competence_year(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """December paid in January still locates Alghero in Sardinia."""
    facts = replace(RESIDENT_ALGHERO, regione=None)
    request = period_request(
        period(commercio_l4(), 12, facts=facts, payment_date=date(2027, 1, 8))
    )
    repo = bundled_repository()
    bundled_rules = repo.load_surtax_rules

    def rules_available_in_2026(year: int) -> SurtaxRules | None:
        return bundled_rules(year) if year == 2026 else None

    monkeypatch.setattr(repo, "load_surtax_rules", rules_available_in_2026)
    assert with_domicile_region(request, repo) == replace(request, regione="IT-88")


def test_an_unknown_comune_names_no_region() -> None:
    """Z999 is in no table: the request comes back unchanged."""
    request = _request(None, "Z999")
    assert with_domicile_region(request, bundled_repository()) is request


def test_a_stated_region_is_kept_even_when_the_comune_names_another() -> None:
    """Lazio is stated for a comune of Sardinia: the run keeps Lazio as given."""
    request = _request("IT-62", "A192")
    assert with_domicile_region(request, bundled_repository()) is request


def test_no_comune_and_no_region_leave_the_request_unchanged() -> None:
    """Nothing to derive from: the request comes back as it is."""
    request = _request(None, None)
    assert with_domicile_region(request, bundled_repository()) is request
