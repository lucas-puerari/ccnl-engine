"""Renewal 2025, Art. 2, PDF p. 19: the pay of an apprentice.

"Durante il rapporto di apprendistato, la retribuzione spettante è composta
dal minimo contrattuale del livello in cui l'apprendista è stato
inquadrato": destination F, classified in H, January 2026: EUR 1,796.11
alone. A worker of level H has the EUR 33.00 of the Annex 1 substitute too.
"""

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.employment.inputs import Apprentice
from tests.knowledge.italian_payroll_engine.turismo_cases import run

_CCNL = "gomma-plastica-federazione-gomma-plastica"
pytestmark = pytest.mark.census("gomma-plastica-federazione-gomma-plastica")


def test_an_apprentice_is_paid_the_minimum_alone() -> None:
    """EUR 1,796.11 for the apprentice, EUR 1,829.11 for the worker of level H."""
    contract = Apprentice(months_elapsed=6, track="professionalizzante", levels_below=2)
    facts = {"level_code": "F", "contract_type": contract}
    hired = date(2025, 7, 1)
    apprentice = run("regular", 1, ccnl=_CCNL, hired=hired, employment=facts)
    worker = run("regular", 1, ccnl=_CCNL, hired=hired, employment={"level_code": "H"})
    assert apprentice.period_gross == Decimal("1796.11")
    assert worker.period_gross == Decimal("1829.11")
