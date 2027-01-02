"""Legno-arredamento Tabella 1: impiegati up to AD2, quadri at AD3 alone.

"AC 5 = ex 6^ categoria: solo impiegati", "AD 1 = nuova categoria 6 + impiegati",
"AD 2 = ex 7^ categoria: solo impiegati", "AD 3 = ex 7^ categoria: quadri" (PDF
p. 47).  March 2026, with three seniority steps of a hire of 1 January 2020:

- AC5: 2,239.93 + 527.94 + 10.33 + 3 x 13.07 = 2,817.41;
- AD1: 2,358.74 + 529.75 + 10.33 + 3 x 13.92 = 2,940.58;
- AD2: 2,478.22 + 531.91 + 10.33 + 3 x 14.77 = 3,064.77.
The firm has a second-level agreement: no guarantee element (2020 art. 39.2).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("legno-arredamento-federlegno")

_CCNL = "legno-arredamento-federlegno"
_FIRM = EmployerProfile(headcount=Headcount(20), second_level_premium=True)
_IMPIEGATO, _QUADRO = WorkerCategory.IMPIEGATO, WorkerCategory.QUADRO


@pytest.mark.parametrize(
    ("level", "gross"),
    [("AC5", "2817.41"), ("AD1", "2940.58"), ("AD2", "3064.77")],
)
def test_the_month_of_an_impiegato(level: str, gross: str) -> None:
    """The impiegato is admitted and stays one when nothing is stated."""
    for category in (_IMPIEGATO, None):
        result = commercio_run(
            ccnl_id=_CCNL, level_code=level, category=category, employer=_FIRM
        )

        assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("level", "category"),
    [("AC5", _QUADRO), ("AD1", _QUADRO), ("AD2", _QUADRO), ("AD3", _IMPIEGATO)],
)
def test_the_category_the_level_does_not_have(
    level: str, category: WorkerCategory
) -> None:
    """A quadro is at AD3 and nowhere else."""
    with pytest.raises(InvalidInputError, match="is not admitted by level"):
        commercio_run(ccnl_id=_CCNL, level_code=level, category=category)
