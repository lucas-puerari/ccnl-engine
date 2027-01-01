"""Tessile moda artigianato: holidays on a Sunday and the quadri level.

25 April 2027 is a Sunday.  Level 3, monthly pay 1,606.03: Art. 111 pays the
operaio 8 hours, 1,606.03 / 173 x 8 = 74.27; Art. 115 the impiegato 1/26,
61.77.  Art. 29: level 6S is the quadri.
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.inputs import WorkerCategory

pytestmark = pytest.mark.legal_scenario

_CCNL = "tessile-moda-artigianato-confartigianato"


def test_level_6s_is_the_quadri() -> None:
    """Art. 29: '6° super - quadri'."""
    assert load_ccnl(_CCNL).level_by_code("6S").category is WorkerCategory.QUADRO
