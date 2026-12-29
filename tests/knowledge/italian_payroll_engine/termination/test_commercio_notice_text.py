"""Commercio Confcommercio arts. 251 and 256, the notice tables of the 2026 text.

Calendar days from the 1st or the 16th of each month (PDF pp. 245-248):

========================  =======  ========  ======
Levels                    <= 5 y   5-10 y    > 10 y
========================  =======  ========  ======
dismissal Q, 1            60       90        120
dismissal 2, 3            30       45        60
dismissal 4, 5            20       30        45
dismissal 6, 7            15       20        20
resignation Q, 1          45       60        90
resignation 2, 3          20       30        45
resignation 4, 5          15       20        30
resignation 6, 7          10       15        15
========================  =======  ========  ======
"""

from __future__ import annotations

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.employment.period.inputs import TerminationCause
from italian_payroll_engine.termination.notice.types import NoticeStart

_WORK = load_ccnl("commercio-confcommercio").work_rules
_RULES = None if _WORK is None else _WORK.notice
_D, _R = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION
#: Months of service in each band of the text: the last day of "fino a
#: cinque anni compiuti", of "fino a dieci" and one past ten years.
_SERVICE = (60, 120, 121)
_TABLE = {
    (_D, ("Q", "1")): (60, 90, 120),
    (_D, ("2", "3")): (30, 45, 60),
    (_D, ("4", "5")): (20, 30, 45),
    (_D, ("6", "7")): (15, 20, 20),
    (_R, ("Q", "1")): (45, 60, 90),
    (_R, ("2", "3")): (20, 30, 45),
    (_R, ("4", "5")): (15, 20, 30),
    (_R, ("6", "7")): (10, 15, 15),
}
_CASES = [
    (cause, level, months, days)
    for (cause, levels), row in _TABLE.items()
    for level in levels
    for months, days in zip(_SERVICE, row, strict=True)
]


@pytest.mark.census("commercio-confcommercio")
@pytest.mark.parametrize(("cause", "level", "months", "days"), _CASES)
def test_the_tables_of_arts_251_and_256(
    cause: TerminationCause, level: str, months: int, days: int
) -> None:
    """Every cell of the two tables, in calendar days."""
    assert _RULES is not None
    band = _RULES.band(level, cause, months)

    assert band is not None
    assert (band.months, band.days, band.working_days) == (0, days, False)


@pytest.mark.census("commercio-confcommercio")
def test_the_terms_run_from_the_first_or_the_sixteenth() -> None:
    """'a decorrere dal primo o dal sedicesimo giorno di ciascun mese'."""
    assert _RULES is not None
    assert _RULES.starts is NoticeStart.FIRST_OR_SIXTEENTH
