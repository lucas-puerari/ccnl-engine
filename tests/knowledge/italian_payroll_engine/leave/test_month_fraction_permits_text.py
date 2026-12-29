"""The permits of a month worked in part, Logistica staff and Autoscuole.

- Logistica, testo unico of 25 September 2025: art. 9 c. 14 (p. 28), 40 hours
  "in ragione di anno di servizio o frazione di esso"; art. 14 c. 1 (p. 40), the
  four abolished holidays "in ragione d'anno".  Autoscuole, 28 February 2023:
  art. 12 c. 1 (p. 16), the same words of art. 14.
- None of them says how a month in part counts.  The 13th, the 14th and the
  ferie of both agreements do: "Le frazioni di mese non superiori ai 15 giorni
  non saranno calcolate mentre saranno considerate come mese intero se superiori
  a 15 giorni" (Logistica arts. 18, 19 and 24, pp. 41, 42 and 45; Autoscuole
  arts. 18, 19 and 22, pp. 20-21).

June 2026, thirty days.  Hired on the 10th, twenty-one days: the month, 32 / 12 =
2.6667 hours and 40 / 12 = 3.3333.  Hired on the 19th, twelve days: nothing.  An
absence that suspends the accrual: a day leaves twenty-nine, from the 1st to the
10th twenty, the month; from the 1st to the 19th eleven, nothing.

The 40 hours follow the absences without pay in proportion too (art. 9 c. 14):
June has twenty-one working days, the 2nd left out, and one day leaves 20/21,
3.1746.

Hired on 10 June and left on the 30th: Logistica, level 3, 1,946.84 / 168 =
11.5883 an hour, 30.90 for the holidays and 38.63 for the 40 hours; Autoscuole,
level 4, 1,509.81 / 170 = 8.8812, 23.68.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from tests.knowledge.italian_payroll_engine.leave.unpaid_absence_cases import (
    accrued,
    month,
    paid,
)

_LOGISTICA = "logistica-trasporto-confetra"
_AUTOSCUOLE = "autoscuole-unasca"
_LEVEL = {_LOGISTICA: "3", _AUTOSCUOLE: "4"}
_WHOLE = Decimal("2.6667")
_NONE = Decimal("0.0000")


def _suspended(first: int, last: int) -> AbsenceEvent:
    return AbsenceEvent(
        date(2026, 6, first),
        Decimal(8),
        end_date=date(2026, 6, last),
        hourly_rate=Decimal(5),
        suspends_accrual=True,
    )


@pytest.mark.parametrize(
    "ccnl",
    [
        pytest.param(
            _LOGISTICA, marks=pytest.mark.census("logistica-trasporto-confetra")
        ),
        pytest.param(_AUTOSCUOLE, marks=pytest.mark.census("autoscuole-unasca")),
    ],
)
@pytest.mark.parametrize(("day", "hours"), [(10, _WHOLE), (15, _WHOLE), (16, _NONE)])
def test_the_month_of_the_hire(ccnl: str, day: int, hours: Decimal) -> None:
    """Sixteen days of June, from the 15th, make the month and fifteen do not."""
    result = month(ccnl, _LEVEL[ccnl], of=6, hired=date(2026, 6, day))

    assert accrued(result)["ex_festivita"] == hours


@pytest.mark.parametrize(
    "ccnl",
    [
        pytest.param(
            _LOGISTICA, marks=pytest.mark.census("logistica-trasporto-confetra")
        ),
        pytest.param(_AUTOSCUOLE, marks=pytest.mark.census("autoscuole-unasca")),
    ],
)
@pytest.mark.parametrize(
    ("first", "last", "hours"),
    [(10, 10, _WHOLE), (1, 10, _WHOLE), (1, 19, _NONE)],
    ids=["one-day", "to-the-10th", "to-the-19th"],
)
def test_a_suspended_day_leaves_the_month(
    ccnl: str, first: int, last: int, hours: Decimal
) -> None:
    """The holidays need more than fifteen days out of the absence."""
    result = month(ccnl, _LEVEL[ccnl], _suspended(first, last), of=6)

    assert accrued(result)["ex_festivita"] == hours


@pytest.mark.census("logistica-trasporto-confetra")
def test_the_forty_hours_of_the_staff() -> None:
    """The month of the hire counts by the same rule, a day off by its share."""
    hired = month(_LOGISTICA, "3", of=6, hired=date(2026, 6, 10))
    late = month(_LOGISTICA, "3", of=6, hired=date(2026, 6, 19))
    absent = month(_LOGISTICA, "3", _suspended(10, 10), of=6)

    assert accrued(hired)["rol"] == Decimal("3.3333")
    assert accrued(late)["rol"] == _NONE
    assert accrued(absent)["rol"] == Decimal("3.1746")


@pytest.mark.parametrize(
    ("ccnl", "amounts"),
    [
        pytest.param(
            _LOGISTICA,
            {"rol": "38.63", "ex_festivita": "30.90"},
            marks=pytest.mark.census("logistica-trasporto-confetra"),
        ),
        pytest.param(
            _AUTOSCUOLE,
            {"ex_festivita": "23.68"},
            marks=pytest.mark.census("autoscuole-unasca"),
        ),
    ],
)
def test_the_hours_left_of_a_short_job(ccnl: str, amounts: dict[str, str]) -> None:
    """Hired on 10 June and left on the 30th: the hours of the month are paid."""
    result = month(
        ccnl, _LEVEL[ccnl], of=6, hired=date(2026, 6, 10), ended=date(2026, 6, 30)
    )
    found = paid(result)

    assert {key: found[key] for key in amounts} == {
        key: Decimal(value) for key, value in amounts.items()
    }
