"""Autoscuole art. 32: level 1 holds operai and impiegati.

"a) mesi 4 (quattro) per i quadri intermedi; b) mesi 2 (due) per tutti gli
altri lavoratori. [...] Nel caso di dimissioni da parte dell'impiegato i
termini di preavviso sono ridotti alla metà."  Level 1 (fattorino, addetto
alle pulizie, usciere) holds both categories, so its resignation needs the
worker's category; its dismissal does not.
"""

from __future__ import annotations

from datetime import date

from italian_payroll_engine.employment.period.inputs import TerminationCause
from tests.integration.italian_payroll_engine.termination.notice.test_handlers import (
    _march,
)

_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


def test_level_1_resigning_without_a_category_is_asked_it() -> None:
    """Both bands of a level 1 resignation are for a category."""
    decisions, issues = _march(
        "autoscuole-unasca",
        "1",
        None,  # type: ignore[arg-type]
        _R,
        date(2026, 3, 2),
        date(2026, 3, 2),
    )

    assert decisions == []
    assert "notice_category_unknown" in issues
