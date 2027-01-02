"""Area Tessile/Moda, Chimica/Ceramica artigianato, arts. 49-53: ferie and permits.

Signed text of 16 July 2024 (PDF a42631366ff4, pp. 81-84):

- Tessile/Moda: four weeks whatever the service, a twelfth for a part of a month of
  two weeks or more; 4 days for the abolished holidays ("8 ore per regime di
  prestazione su 5 giorni e 6,34 ore per prestazione su 6 giorni") and 16 hours,
  those left paid "entro la fine dell'anno solare successivo";
- Chimica, Gomma-Plastica, Vetro: 160 hours, 176 past 10 years, 184 past 15;
- Ceramica: 160 hours and a day more past 12 years;
- both: 4 days and 16 hours, a part of a month past 15 days counts whole; the 16
  hours left are paid "entro il 31 gennaio dell'anno successivo".

Hired on 1 January 2025, no increment.  Textile level 3 in March 2026: 1,551.03 /
173 = 8.965491 an hour; chimica 1,649.46 / 173 = 9.534451.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import LeaveBalance, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = pytest.mark.census("tessile-moda-artigianato-confartigianato")
_ROL, _EX = LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA


def _month(
    subsector: str | None,
    month: int = 3,
    *,
    week: int = 5,
    **facts: Any,  # noqa: ANN401
) -> PeriodResult:
    return run(
        "regular",
        month,
        ccnl="tessile-moda-artigianato-confartigianato",
        employment={
            "level_code": "D" if subsector == "ceramica" else "3",
            "category": WorkerCategory.OPERAIO,
            "full_time_week_days": week,
        },
        employer={"subsector": subsector},
        **facts,
    )


def _year(result: PeriodResult) -> dict[str, str]:
    """Return twelve times the hours and days accrued in the month.

    Returns:
        The year of each bucket.
    """
    return {
        str(b.bucket): f"{round(b.accrued * 12, 2).normalize():f}"
        for b in result.leave_balances
        if b.accrued
    }


def _paid(result: PeriodResult) -> dict[str, str]:
    return {
        i.item_id.removeprefix("leave_").partition("_20")[0]: str(i.amount)
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }


@pytest.mark.parametrize(
    ("subsector", "hired", "week", "ferie", "abolished"),
    [
        (None, date(2025, 1, 1), 5, "20", "32"),
        (None, date(2010, 1, 1), 5, "20", "32"),
        (None, date(2010, 1, 1), 6, "24", "25.36"),
        ("occhialeria", date(2010, 1, 1), 5, "20", "32"),
        ("chimica", date(2016, 6, 1), 5, "20", "32"),
        ("chimica", date(2015, 12, 1), 5, "22", "32"),
        ("vetro", date(2010, 1, 1), 5, "23", "32"),
        ("ceramica", date(2014, 6, 1), 5, "20", "32"),
        ("ceramica", date(2013, 1, 1), 5, "21", "32"),
    ],
)
def test_the_leave_of_a_year(
    subsector: str | None, hired: date, week: int, ferie: str, abolished: str
) -> None:
    """Only chimica, vetro and ceramica have more days with the service."""
    found = _year(_month(subsector, hired=hired, week=week))
    assert found == {"ferie": ferie, "rol": "16", "ex_festivita": abolished}


@pytest.mark.parametrize(
    ("subsector", "day", "accrues"),
    [
        (None, 18, True),
        (None, 19, False),
        ("chimica", 16, True),
        ("chimica", 17, False),
        ("ceramica", 16, True),
        ("ceramica", 17, False),
    ],
)
def test_the_first_month(subsector: str | None, day: int, accrues: bool) -> None:
    """Two weeks are 14 days of March, "superiori a 15 giorni" are 16."""
    found = _year(_month(subsector, hired=date(2026, 3, day)))
    assert bool(found) is accrues


def _left(bucket: LeaveBucket, hours: int, year: int) -> LeaveBalance:
    return LeaveBalance(bucket, year, Decimal(hours) * 12, Decimal(0))


@pytest.mark.parametrize(
    ("subsector", "month", "paid"),
    [
        (None, 1, {}),
        # 1,606.03 from October 2026; x 13 / 12 = 1,739.87, over 173.
        (None, 12, {"rol": "160.91", "ex_festivita": "80.46"}),
        ("chimica", 1, {"rol": "152.55"}),
    ],
)
def test_the_hours_of_2025_left(
    subsector: str | None, month: int, paid: dict[str, str]
) -> None:
    """16 and 8 hours: textile by December 2026, the 16 of chimica by January.

    Art. 49 D) (p. 82) pays them "con la retribuzione globale di fatto", which
    art. 33 (p. 74) says holds the "gratifica natalizia"; art. 50 names no pay.
    """
    left = [_left(_ROL, 16, 2025)]
    if subsector is None:
        left.append(_left(_EX, 8, 2025))
    opening = fresh_tax_year(2026, leave_balances=tuple(left))
    assert _paid(_month(subsector, month, opening=opening)) == paid


def test_the_abolished_holidays_of_the_chemical_year_end_in_december() -> None:
    """Art. 49 p. 82: "entro il 31 dicembre [...] e non è cumulabile".

    8 hours left and the 32 / 12 of December, 10.6667 x 1,716.46 / 173.
    """
    opening = fresh_tax_year(2026, leave_balances=(_left(_EX, 8, 2026),))
    paid = _paid(_month("chimica", 12, opening=opening))
    assert paid == {"ex_festivita": "105.83"}


@pytest.mark.parametrize(
    ("subsector", "week", "paid"),
    [
        # 20 / 12 x 71.7239, 32 / 12 and 16 / 12 x 8.965491.
        (None, 5, {"ferie": "119.54", "ex_festivita": "23.91", "rol": "11.95"}),
        # 24 / 12 x 1,551.03 / 25.95, 25.36 / 12 hours.
        (None, 6, {"ferie": "119.54", "ex_festivita": "18.95", "rol": "11.95"}),
        # 20 / 12 x 76.2756, 32 / 12 and 16 / 12 x 9.534451.
        ("chimica", 5, {"ferie": "127.13", "ex_festivita": "25.43", "rol": "12.71"}),
    ],
)
def test_the_leave_left_at_the_end(
    subsector: str | None, week: int, paid: dict[str, str]
) -> None:
    """The twelfth of March paid on 31 March."""
    result = _month(subsector, week=week, ended=date(2026, 3, 31))
    assert _paid(result) == paid
