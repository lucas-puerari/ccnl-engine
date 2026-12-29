"""DMO arts. 42, 231, 232 and 236: the notice.

Testo Unico of 29 September 2025, PDF pp. 24 and 64-65, "giorni di calendario", "a
decorrere dal primo o dal sedicesimo giorno di ciascun mese":

========================  =======  ========  ======
Levels                    <= 5 y   5-10 y    > 10 y
========================  =======  ========  ======
dismissal Q, I            60       90        120
dismissal II, III         30       45        60
dismissal IV, V           20       30        45
dismissal VI, VII         15       20        20
resignation Q, I          45       60        90
resignation II, III       20       30        45
resignation IV, V         15       20        30
resignation VI, VII       10       15        15
========================  =======  ========  ======

At the end of the training of an apprentice: "un preavviso scritto pari a 30 giorni
decorrente dalla scadenza del periodo di formazione".

By hand, level IV hired on 1 January 2024: 1,781.68 a month, 2,078.63 with the ratei
of the 13th and the 14th.  Fifteen days from 16 March on an act of 10 March, the
last day of work the 26th: four days, 2,078.6267 x 4 / 30 = 277.15.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

pytestmark = pytest.mark.census("dmo-federdistribuzione")

_WORK = load_ccnl("dmo-federdistribuzione").work_rules
_RULES = None if _WORK is None else _WORK.notice
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
#: Months of service in each band: the last of "fino a cinque anni", of "fino a
#: dieci" and one past ten years.
_SERVICE = (60, 120, 121)
_TABLE = {
    (_D, ("Q", "I")): (60, 90, 120),
    (_D, ("II", "III")): (30, 45, 60),
    (_D, ("IV", "V")): (20, 30, 45),
    (_D, ("VI", "VII")): (15, 20, 20),
    (_R, ("Q", "I")): (45, 60, 90),
    (_R, ("II", "III")): (20, 30, 45),
    (_R, ("IV", "V")): (15, 20, 30),
    (_R, ("VI", "VII")): (10, 15, 15),
}
_CASES = [
    (cause, level, months, days)
    for (cause, levels), row in _TABLE.items()
    for level in levels
    for months, days in zip(_SERVICE, row, strict=True)
]
_WORKER = Leaver("dmo-federdistribuzione", "IV", date(2024, 1, 1))
_ACT, _LEFT = date(2026, 3, 10), date(2026, 3, 26)


@pytest.mark.parametrize(("cause", "level", "months", "days"), _CASES)
def test_the_tables_of_arts_231_and_236(
    cause: TerminationCause, level: str, months: int, days: int
) -> None:
    """Every cell of the two tables, in calendar days."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months)

    assert band is not None
    assert (band.months, band.days, band.working_days) == (0, days, False)


def test_the_start_and_the_apprentice() -> None:
    """The 1st or the 16th; 30 days at the end of the apprenticeship."""
    assert _RULES is not None
    assert _RULES.starts is NoticeStart.FIRST_OR_SIXTEENTH
    assert _RULES.apprentice_end_days == 30


def test_the_days_of_notice_missing() -> None:
    """277.15 from a worker who leaves early, to one the employer lets go."""
    debt = terminate(_WORKER, _ACT, _R, ended=_LEFT)
    owed = terminate(_WORKER, _ACT, _R, ended=_LEFT, early_end=True)

    assert decision(debt, "notice_withheld_from_worker").amount == Decimal("277.15")
    assert decision(owed, "notice_indemnity_due").amount == Decimal("277.15")
