"""CED art. 111 lett. b: 25% of the retribuzione di fatto on a fixed shift.

"per i soli lavoratori che svolgono la propria prestazione lavorativa a
turno fisso notturno e/o festivo [...] un'indennità pari al 25% della
retribuzione di fatto di cui all'articolo 168".  Level 3 in March 2026:
1861.71 x 0.25 = 465.4275 -> 465.43.  Level Q adds its indennità di
funzione: (2698.46 + 250.00) x 0.25 = 737.115 -> 737.12.  Without the role,
nothing.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.agreement.types import TaxSector
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.rules import _level_chain
from italian_payroll_engine.period.context.agreement.services import (
    with_employer_sector,
)

_CED = load_ccnl("ced-assoced")
_ROLE = frozenset({"turno_fisso_notturno_festivo"})


@pytest.mark.census("ced-assoced")
@pytest.mark.parametrize(
    ("level", "roles", "amount"),
    [
        ("3", _ROLE, "465.43"),
        ("Q", _ROLE, "737.12"),
        ("3", frozenset(), "0"),
    ],
)
def test_fixed_shift_allowance(level: str, roles: frozenset[str], amount: str) -> None:
    """A quarter of the monthly retribuzione di fatto, for the role only."""
    chain = _level_chain(
        _CED,
        _CED.level_by_code(level),
        0,
        roles,
        date(2026, 3, 1),
        is_apprentice=False,
        seniority_months=0,
    )
    paid = {item.code: value for item, value in chain.allowances}
    assert paid.get("TURNO_FISSO_NOTTURNO_FESTIVO", Decimal(0)) == Decimal(amount)


def test_the_employer_states_its_inps_sector() -> None:
    """Software production and data processing are industria (CSC 10635).

    Without a stated sector the run reads the terziario and leaves the three
    sectors open; an industria employer is read in the industria.
    """
    ccnl, open_sectors = with_employer_sector(_CED, None)
    assert ccnl.meta.tax_sector is TaxSector.TERZIARIO
    assert open_sectors == (
        TaxSector.ARTIGIANATO,
        TaxSector.INDUSTRIA,
        TaxSector.TERZIARIO,
    )
    stated, left = with_employer_sector(_CED, TaxSector.INDUSTRIA)
    assert stated.meta.tax_sector is TaxSector.INDUSTRIA
    assert left == ()
