"""CCNLs that deduct each hour not worked: the quota and the hours worked.

- Edilizia ANCE impiegati (text of 21 February 2025, PDF p. 43), art. 44: "Per
  determinare la quota oraria dei singoli elementi del trattamento economico
  globale assunti a base di calcolo per i vari istituti contrattuali, si divide
  l'importo mensile degli elementi stessi per centosettantatre".  Level 4,
  July 2026: 2,095.89 / 173 x 8 = 96.92 a day.
- Materiali da costruzione PMI, Disciplina Lapidei (PDF p. 91), art. 24: "Le
  quote orarie degli elementi mensilizzati della retribuzione si ottengono
  dividendo gli elementi stessi per 174".  Level 5, with the EDR of 10.33, one
  of those elements: 2,025.18 / 174 x 8 = 93.11.
- Aziende termali (PDF p. 45), art. 35: "le quote relative alle ore normali non
  lavorate [...] saranno calcolate dividendo per 173,33 la retribuzione
  mensile".  Level 3: 79.40 a day.

July 2026 has 23 Mondays to Fridays, 184 hours: 176 of absence are over the
divisor.  The day worked keeps its eight hours: that is our reading, the letter
of the clauses alone leaves what the 176 hours do not take.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent, SicknessEpisode
from tests.knowledge.italian_payroll_engine.support import regular_period

_ANCE = "edilizia-ance-impiegati"
_MATERIALI = "materiali-costruzione-lapidei-confapi"
_TERME = "aziende-termali-federterme"


def _deducted(ccnl: str, level: str, hours: int, last: int) -> Decimal:
    """Return what ``hours`` of absence from 1 July 2026 deduct.

    Returns:
        The deduction of the run, positive.
    """
    event = AbsenceEvent(date(2026, 7, 1), Decimal(hours), end_date=date(2026, 7, last))
    result = regular_period(
        ccnl_id=ccnl, level_code=level, year=2026, month=7, events=(event,)
    )
    return result.unpaid_absence_deduction


@pytest.mark.parametrize(
    ("ccnl", "level", "hour", "day"),
    [
        (_ANCE, "4", "12.11", "96.92"),
        (_MATERIALI, "5", "11.64", "93.11"),
        (_TERME, "3", "9.92", "79.40"),
    ],
)
def test_each_hour_not_worked_is_a_quota_of_the_month(
    ccnl: str, level: str, hour: str, day: str
) -> None:
    """2,095.89 / 173, 2,025.18 / 174 and 1,720.22 / 173.33: one hour, then eight."""
    assert _deducted(ccnl, level, 1, 1) == Decimal(hour)
    assert _deducted(ccnl, level, 8, 1) == Decimal(day)


@pytest.mark.parametrize(
    ("ccnl", "level", "pay", "day"),
    [
        (_ANCE, "4", "2095.89", "96.92"),
        (_MATERIALI, "5", "2025.18", "93.11"),
        (_TERME, "3", "1720.22", "79.40"),
    ],
)
def test_the_day_worked_keeps_its_hours(
    ccnl: str, level: str, pay: str, day: str
) -> None:
    """176 hours of 184 are over the divisor: the pay less eight hours."""
    assert _deducted(ccnl, level, 176, 30) == Decimal(pay) - Decimal(day)


def test_a_sick_day_of_the_lapidei_stays_a_twenty_sixth() -> None:
    """Art. 51 is silent on the quota: 2,025.18 / 26 x 5 = 389.46, our reading."""
    sick = SicknessEpisode("s", date(2026, 2, 2), date(2026, 2, 6))
    result = regular_period(
        ccnl_id=_MATERIALI, level_code="5", year=2026, month=2, events=(sick,)
    )
    assert result.unpaid_absence_deduction == Decimal("389.46")
