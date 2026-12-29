"""Chimica affini PMI, art. 11 (text of 2009, PDF pp. 50 and 56): the levels.

"lavoratori svolgenti mansioni di cui al parametro B) limitatamente ai primi dodici
mesi di effettiva prestazione lavorativa (parametro A)": they pass to B after a
year.  The minimi of November 2026: A 1,690.69, B 1,830.43, 139.74 more a month.

The quadro, H, has 160.00 a month of indennità di funzione beside the 3,168.51, in
the tredicesima too: 3,328.51.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from functools import partial

import pytest

from italian_payroll_engine.employment.fact.passage.rules import LEVEL_PASSAGE_REACHED
from italian_payroll_engine.inputs import WorkerCategory
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import IMPIEGATO, paid
from tests.knowledge.italian_payroll_engine.federmeccanica_cases import run as _run

pytestmark = pytest.mark.census("chimica-affini-pmi-unionchimica")

run = partial(_run, ccnl="chimica-affini-pmi-unionchimica")


def test_a_year_at_the_level_a() -> None:
    """A notice when the twelve months end: the job is a fact of the caller."""
    ended = run(11, level="A", hired=date(2025, 11, 30))
    later = run(11, level="A", hired=date(2025, 12, 1))
    (notice,) = (i for i in ended.notices if i.code == LEVEL_PASSAGE_REACHED)

    assert "from level A to level B after 12 months" in notice.message
    assert "139.74" in notice.message
    assert LEVEL_PASSAGE_REACHED not in {i.code for i in later.notices}
    assert paid(ended, "base_salary_2026-11-regular") == Decimal("1690.69")


def test_the_function_allowance_of_a_quadro() -> None:
    """160.00 to the level H alone."""
    quadro = partial(
        run, level="H", category=WorkerCategory.QUADRO, hired=date(2026, 1, 1)
    )
    code = "allowance_IND_FUN_2026-09-regular"

    assert paid(quadro(9), code) == Decimal("160.00")
    assert quadro(12, thirteenth=True).period_gross == Decimal("3328.51")
    assert paid(run(9, level="G", category=IMPIEGATO), code) == 0
