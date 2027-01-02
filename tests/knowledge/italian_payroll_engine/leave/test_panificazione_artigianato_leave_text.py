"""Artisan bakeries: 173 hours of ferie, 16 of permits, 4 days of rest.

Signed text of 6 June 2024, PDF pages of the FLAI print.

- Art. 29 (p. 70): "un periodo di ferie con la retribuzione commisurata all'orario
  contrattuale pari a 173 ore".
- Art. 30 (p. 71): a twelfth for each month, "le frazioni di mese, pari o superiori
  a 15 giorni" included.
- Art. 22 (p. 62): "permessi retribuiti pari a 16 ore per anno solare", a twelfth
  for a fraction "superiore a 15 giorni"; the part not taken "direttamente
  retribuita al lavoratore entro il 31 gennaio dell'anno successivo".
- Art. 28 (pp. 69-70): "altrettanti permessi giornalieri retribuiti" for the four
  abolished holidays, to be taken within the year, "non è cumulabile".
- Art. 31 (p. 71): the hour is the monthly pay over 173.

Level A2: 1,883.17 in January 2026, 1,926.17 from April.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest

from italian_payroll_engine.events import LeaveBucket
from italian_payroll_engine.inputs import LeaveBalance, WeeklyHours, WorkerCategory
from tests.knowledge.italian_payroll_engine.balance.builders import fresh_tax_year
from tests.knowledge.italian_payroll_engine.turismo_cases import run

pytestmark = pytest.mark.census("panificazione-artigianato-confartigianato")

_CCNL = "panificazione-artigianato-confartigianato"
_FERIE, _ROL, _EX = LeaveBucket.FERIE, LeaveBucket.ROL, LeaveBucket.EX_FESTIVITA
_WORKER: dict[str, Any] = {"level_code": "A2", "category": WorkerCategory.OPERAIO}


def _twelfths(bucket: LeaveBucket, year: str, months: int) -> LeaveBalance:
    return LeaveBalance(bucket, 2026, Decimal(year) * months, Decimal(0))


@pytest.mark.parametrize(
    ("hired", "worker", "year"),
    [
        pytest.param(date(2020, 1, 1), {}, ("21.625", "16", "32"), id="operaio"),
        pytest.param(
            date(2020, 1, 1),
            {"full_time_week_days": 6},
            ("25.95", "16", "26.667"),
            id="six-days",
        ),
        pytest.param(
            date(2020, 1, 1),
            {
                "weekly_hours": WeeklyHours(Decimal(20)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
            ("21.625", "8", "16"),
            id="half-time",
        ),
        pytest.param(date(2026, 5, 16), {}, ("21.625", "16", "32"), id="sixteen-days"),
        pytest.param(date(2026, 4, 16), {}, ("21.625", "0", "32"), id="fifteen-days"),
    ],
)
def test_the_year_of_leave(
    hired: date, worker: dict[str, Any], year: tuple[str, str, str]
) -> None:
    """173 hours are 21.625 days of eight or 25.95 of 6 h 40, a twelfth a month.

    Hired on 16 April, fifteen days of the month: a twelfth of ferie and of the
    days of rest, none of the 16 hours.
    """
    month = 4 if hired == date(2026, 4, 16) else 5
    result = run("regular", month, ccnl=_CCNL, hired=hired, employment=_WORKER | worker)
    accrued = {b.bucket: b.accrued * 12 for b in result.leave_balances}

    expected = dict(zip((_FERIE, _ROL, _EX), map(Decimal, year), strict=True))
    assert {k: round(accrued.get(k, Decimal(0)), 3) for k in expected} == expected


@pytest.mark.parametrize(
    ("days", "ferie", "ex_hours", "ex_paid"),
    [
        pytest.param(None, "21.625", "32", "178.14", id="five-days"),
        pytest.param(
            6, "25.95", "26.66666666666666666666666667", "148.45", id="six-days"
        ),
    ],
)
def test_the_leave_left_at_the_end(
    days: int | None, ferie: str, ex_hours: str, ex_paid: str
) -> None:
    """January to June: 86.5 hours of ferie, 963.09 (half the month), 8 of permits.

    The hour is 1,926.17 / 173 = 11.1339: 89.07 for the permits; the days of rest
    are 16 hours on five days, 13.33 on six.
    """
    left = (
        _twelfths(_FERIE, ferie, 5),
        _twelfths(_ROL, "16", 5),
        _twelfths(_EX, ex_hours, 5),
    )
    result = run(
        "regular",
        6,
        ccnl=_CCNL,
        hired=date(2026, 1, 1),
        ended=date(2026, 6, 30),
        employment=_WORKER | {"full_time_week_days": days},
        opening=fresh_tax_year(2026, leave_balances=left),
    )

    paid = {
        i.item_id.removeprefix("leave_").rsplit("_", 1)[0]: i.amount
        for i in result.pay_items
        if i.item_id.startswith("leave_")
    }
    assert paid == {
        "ferie": Decimal("963.09"),
        "rol": Decimal("89.07"),
        "ex_festivita": Decimal(ex_paid),
    }


def test_the_permits_of_the_year_before_are_paid_in_january() -> None:
    """16 hours of 1,883.17 / 173: 174.17; the days of rest are not paid."""
    left = (
        LeaveBalance(_ROL, 2025, Decimal(16) * 12, Decimal(0)),
        LeaveBalance(_EX, 2025, Decimal(32) * 12, Decimal(0)),
    )
    result = run(
        "regular",
        1,
        ccnl=_CCNL,
        employment=_WORKER,
        opening=fresh_tax_year(2026, leave_balances=left),
    )

    assert result.period_gross == Decimal("1883.17") + Decimal("174.17")
