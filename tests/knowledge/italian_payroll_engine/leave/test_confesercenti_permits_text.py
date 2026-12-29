"""Confesercenti arts. 93, 94, 161 and 162 (text of 2026, pp. 65, 121-122).

Art. 161: 32 hours for the four abolished holidays, "ulteriori [...] 56 ore
annuali [...] per le aziende fino a 15 dipendenti", 16 more above 15; for whoever
is hired after 1 March 2011 those further hours count "in misura pari al 50%,
decorsi due anni dall'assunzione e in misura pari al 100% decorsi quattro anni".
Art. 162: 26 working days of ferie; art. 94: the same 26 days for a part-time
worker; art. 93: the hours of permit in proportion to the part time.

March 2026, a twelfth: hired on 1 January 2020 all the hours, on 1 January 2023
half, on 1 June 2024 none.  At 20 of 40 hours: 72 / 2 = 36 and 32 / 2 = 16.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import EmployerProfile, Headcount
from italian_payroll_engine.inputs import EmploymentPeriod, WeeklyHours
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.employment.builders import commercio_run

pytestmark = pytest.mark.census("terziario-confesercenti")

_FULL_TIME = Decimal(40)


def _year(headcount: int, hired: date, hours: Decimal = _FULL_TIME) -> list[Decimal]:
    result = commercio_run(
        ccnl_id="terziario-confesercenti",
        level_code="IV",
        employer=EmployerProfile(headcount=Headcount(headcount)),
        employment_period=EmploymentPeriod(hired),
        weekly_hours=WeeklyHours(hours),
        full_time_weekly_hours=WeeklyHours(_FULL_TIME),
    )
    accrued = {b.bucket: round(b.accrued * 12, 6) for b in result.leave_balances}
    return [
        accrued[b]
        for b in (LeaveBucket.FERIE, LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA)
    ]


@pytest.mark.parametrize(
    ("headcount", "hired", "hours"),
    [
        (15, date(2020, 1, 1), 56),
        (16, date(2020, 1, 1), 72),
        (15, date(2023, 1, 1), 28),
        (16, date(2023, 1, 1), 36),
        (16, date(2024, 6, 1), 0),
    ],
    ids=["small", "large", "small-half", "large-half", "first-two-years"],
)
def test_the_hours_of_a_year(headcount: int, hired: date, hours: int) -> None:
    """The size of the firm and the years of service."""
    assert _year(headcount, hired) == [26, hours, 32]


def test_a_part_timer_has_whole_ferie_and_half_the_permits() -> None:
    """Arts. 93 and 94."""
    assert _year(20, date(2020, 1, 1), Decimal(20)) == [26, 36, 16]
