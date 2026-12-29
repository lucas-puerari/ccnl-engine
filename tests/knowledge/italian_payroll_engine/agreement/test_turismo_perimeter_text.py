"""Turismo Federalberghi, art. 1 as replaced on 5 July 2024 (PDF pp. 4-5).

The scope has four points: hotels, open-air businesses, ports and alpine
huts, the hotels with hostels, residences and holiday villages and with the
restaurants, bars and beaches annexed to them under the direct management of
the hotelier.  Ports take the rules of the hotels (art. 242 c. 1 of the 2010
text, PDF p. 189), and so do the others with no rule of their own: they state
no sub-sector.  The public establishments, the beaches that stand alone, the day
hotels, the collective catering and the travel agencies of the text of 2010
are under other CCNL.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.working_time.subsector.rules import subsectors_of
from tests.knowledge.italian_payroll_engine.turismo_cases import MAIN, SMALL, run

_FIPE = "pubblici-esercizi-fipe-angem"
_OUT = {
    "pubblici_esercizi": _FIPE,
    "stabilimenti_balneari_terza_quarta_categoria": _FIPE,
    "alberghi_diurni": _FIPE,
    "ristorazione_collettiva": f"{_FIPE}-ristorazione-collettiva",
    "agenzie_viaggio": "agenzie-viaggio-fiavet",
}


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
@pytest.mark.parametrize("subsector", _OUT)
def test_a_subsector_that_left_the_ccnl_names_the_one_that_governs_it(
    ccnl: str, subsector: str
) -> None:
    """The run is refused with the id of a CCNL of the bundle."""
    governing = _OUT[subsector]
    with pytest.raises(
        InvalidInputError, match=f"is under the CCNL {governing}, one annexed"
    ):
        run("regular", 3, ccnl=ccnl, employer={"subsector": subsector})

    assert load_ccnl(governing).meta.ccnl_id == governing


@pytest.mark.parametrize("ccnl", [MAIN, SMALL])
def test_the_subsectors_inside_are_never_refused(ccnl: str) -> None:
    """The two a rule names, apart from those that have left."""
    bundle = load_ccnl(ccnl)
    left = {s for o in bundle.meta.other_subsectors for s in o.subsectors}

    assert subsectors_of(bundle) == {"aria_aperta", "stabilimenti_balneari"}
    assert left == set(_OUT)


@pytest.mark.census("turismo-federalberghi")
def test_a_business_without_rules_of_its_own_states_no_subsector() -> None:
    """A port, a hut, a hostel or an annexed bar: level 4 of June 2026."""
    result = run("regular", 6)

    assert result.period_gross == Decimal("1695.69")
    assert "subsector" not in {i.fact for i in result.issues}
