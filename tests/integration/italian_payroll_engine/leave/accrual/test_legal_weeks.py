"""A month with sick days that mature the four weeks of the law alone."""

from __future__ import annotations

from tests.knowledge.italian_payroll_engine.federmeccanica_cases import (
    IMPIEGATO,
    OPERAIO,
)
from tests.knowledge.italian_payroll_engine.leave import (
    test_unimatica_sickness_past_comporto_text as text,
)


def test_the_runs_of_a_year() -> None:
    """The facts of the run, on the text of the clause."""
    text.test_what_a_year_matures(OPERAIO, frozenset(), 6, "26.25", 12)
    text.test_what_a_year_matures(IMPIEGATO, text._DISABLED, 5, "21.875", 9)
    text.test_the_ferie_left_at_the_end(OPERAIO, "2085.04")
