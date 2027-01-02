"""Autoferrotranvieri: the days of leave, their allowance and the pay at the end.

Accordo of 10 May 2022, art. 4, p. 2: 8.00 euro "esclusivamente nelle giornate
di ferie", 25 days "fino al 20° anno incluso", 26 "superiore al 20° anno" and
"per gli agenti cui è attribuito un parametro retributivo pari o superiore a
202".  Art. 15 of 1976: the day is the month "dividendo per 30".  The pay of a
day of leave is the retribuzione normale "oltre che" the 8.00 euro, so the
leave left at the end carries both (declared reading).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import LeaveTakenEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    TerminationCause,
)
from italian_payroll_engine.leave.types import LeaveBucket
from tests.knowledge.italian_payroll_engine.autoferro_cases import paid, run

pytestmark = pytest.mark.census("autoferrotranvieri-internavigatori")


@pytest.mark.parametrize(
    ("bucket", "amounts"),
    [(LeaveBucket.FERIE, ["80.00"]), (LeaveBucket.EX_FESTIVITA, [])],
    ids=["ferie", "abolished-holidays"],
)
def test_the_allowance_of_the_days_of_leave(
    bucket: LeaveBucket, amounts: list[str]
) -> None:
    """Ten days of ferie pay 10 x 8.00; the abolished holidays pay none."""
    quantity = Decimal(10) if bucket is LeaveBucket.FERIE else Decimal(13)
    result = run(LeaveTakenEvent(date(2026, 9, 10), bucket, quantity))

    assert paid(result, "INDENNITA_RETRIBUZIONE_FERIE") == [Decimal(a) for a in amounts]


def test_a_month_without_leave_asks_no_days() -> None:
    """The 8.00 euro are of the days of leave: none taken, none asked."""
    result = run()

    assert paid(result, "INDENNITA_RETRIBUZIONE_FERIE") == []
    assert "allowance_eligible_days" not in {i.fact for i in result.issues}


@pytest.mark.parametrize(
    ("level", "hired", "amount"),
    [
        ("175", date(2019, 9, 1), "158.76"),
        ("175", date(2005, 9, 1), "170.93"),
        ("202", date(2019, 9, 1), "182.19"),
    ],
    ids=["25-days", "over-20-years", "parametro-202"],
)
def test_one_month_of_leave_at_the_end(level: str, hired: date, amount: str) -> None:
    """A twelfth of 25 or 26 days, each a thirtieth of the month plus 8.00.

    175, three scatti: 2,046.12 x 25 / 360 = 142.09, plus 200 / 12 = 16.67.
    175, 21 years and six scatti: 2,126.67 x 26 / 360 = 153.59 + 17.33 = 170.93
    (153.5928 + 17.3333).  202, three scatti: 2,282.69 x 26 / 360 = 164.86 +
    17.33 = 182.19 (164.8609 + 17.3333).
    """
    result = run(
        level=level,
        period=EmploymentPeriod(
            hired, date(2026, 9, 30), ended_by=TerminationCause.RESIGNATION
        ),
    )

    assert paid(result, "leave_ferie") == [Decimal(amount)]


@pytest.mark.parametrize(
    ("ended", "amounts"),
    [
        (date(2026, 3, 31), ["64.87"]),
        (date(2026, 5, 31), ["64.87"]),
        (date(2026, 6, 30), ["64.87"]),
        (date(2026, 9, 30), []),
        (date(2026, 11, 30), ["68.20"]),
    ],
    ids=["19-march", "ascension", "corpus-domini", "no-holiday", "4-november"],
)
def test_an_abolished_holiday_not_used(ended: date, amounts: list[str]) -> None:
    """Accordo of 2015, art. 29 (p. 48): "una quota giornaliera di retribuzione".

    19 March, Ascension (14 May 2026), Corpus Domini and 4 November.  The day
    that falls in the month of the exit is a thirtieth of 1,865.57 + 80.55 =
    1,946.12, 64.87; of 2,046.12 in November, 68.20.  29 June is not one of them.
    """
    period = EmploymentPeriod(
        date(2020, 1, 1), ended, ended_by=TerminationCause.RESIGNATION
    )
    result = run(month=ended.month, period=period)

    assert paid(result, "leave_ex_festivita") == [Decimal(a) for a in amounts]
