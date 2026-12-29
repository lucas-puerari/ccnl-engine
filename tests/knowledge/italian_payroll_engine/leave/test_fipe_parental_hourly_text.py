"""FIPE art. 201 c. 2-3 (CCNL of 8 February 2018, p. 141): parental leave by the hour.

"I congedi parentali (astensione facoltativa) possono essere frazionati,
anche a ore secondo quanto previsto dalle vigenti disposizioni di legge, in
misura pari alla metà dell'orario medio giornaliero del periodo di paga
quadrisettimanale o mensile immediatamente precedente": the CCNL repeats
the general criterion of art. 32 c. 1-ter D.Lgs. 151/2001 and sets no
number of hours to a day of leave, so the criterion applies on every day
(INPS circ. 152/2015 par. 2.1).  The 2-day notice of c. 3 is not a payroll
amount.
"""

from datetime import date

import pytest

from italian_payroll_engine.catalog.loaders import load_ccnl

_WORK = load_ccnl("pubblici-esercizi-fipe-angem").work_rules


@pytest.mark.census("pubblici-esercizi-fipe-angem")
def test_the_hourly_leave_follows_the_statutory_criterion() -> None:
    """No hours of its own to a day: half the average daily hours, by law."""
    assert _WORK is not None
    clause = _WORK.parental_hourly
    assert clause is not None

    assert clause.day_hours is None
    assert clause.regulated is False
    assert clause.criterion_on(date(2026, 3, 2)) is True
