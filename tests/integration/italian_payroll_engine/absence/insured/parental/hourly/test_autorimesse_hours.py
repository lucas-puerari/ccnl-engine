"""Autorimesse art. 79: the administrative staff's leave by multiples of an hour.

CCNL ANIASA 2025-2027, art. 79 (PDF p. 126): the day is "la distribuzione
giornaliera dell'orario contrattuale settimanale"; "gli importi orari del
trattamento economico si determinano dividendo la retribuzione giornaliera
per la durata dell'orario giornaliero"; the administrative staff take the
leave "per multipli di un'ora, e comunque non inferiore a 2 (due) ore".

By hand, C4, February 2400.00 with 14 monthly payments: daily base 2400 /
30 + 2 * 2400 / 360 = 93.333333.  2, 3 and 3 hours of an 8-hour day are
one day of leave of a child born on 1 June 2022: INPS 30%, 28.00; the art.
68 top-up to 80% adds 93.333333 * 50% = 46.67.  C4 is paid 1028.05 +
511.44 contingenza + 10.33 EDR + 36.18 EAR = 1586.00 a month; art. 21 makes
the daily pay 1586.00 / 26 = 61.00, so the 8 hours deduct 61.00, as a day
of leave taken whole does (not 8 * 1586.00 / 173 = 73.34).  Hours that make
no whole day are rejected.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    HourlyParentalLeaveEvent,
    InpsSicknessBase,
    LeaveHours,
    ParentalLeaveTaken,
)
from tests.integration.italian_payroll_engine.absence.insured.parental.test_handlers import (  # noqa: E501
    _amounts,
    _run,
)


def _leave(*hours: int) -> HourlyParentalLeaveEvent:
    return HourlyParentalLeaveEvent(
        tuple(
            LeaveHours(date(2026, 3, 2 + i), Decimal(h)) for i, h in enumerate(hours)
        ),
        date(2022, 6, 1),
        ParentalLeaveTaken(0, 0, 0),
        Decimal(8),
        parental_base_pay=InpsSicknessBase(Decimal(2400), Decimal(0)),
        topped_up_days_before=Decimal(0),
        local_hourly_agreement=False,
    )


@pytest.mark.census("autorimesse-ic35")
def test_multiples_of_an_hour_make_a_day_of_leave() -> None:
    """2 + 3 + 3 hours: one day at 30%, topped up to 80%, one day deducted."""
    amounts = _amounts(
        _run(_leave(2, 3, 3), ccnl_id="autorimesse-ic35", level_code="C4")
    )
    assert amounts["maternity_item"] == ("inps", Decimal("28.00"))
    assert amounts["absence_integration_item"] == ("intg", Decimal("46.67"))
    assert amounts["absence_deduction"] == ("abs", Decimal("61.00"))


def test_hours_that_make_no_whole_day_are_rejected() -> None:
    """7 hours of an 8-hour day are not a day of leave INPS counts."""
    with pytest.raises(InvalidInputError, match="whole days of leave"):
        _run(_leave(2, 3, 2), ccnl_id="autorimesse-ic35", level_code="C4")
