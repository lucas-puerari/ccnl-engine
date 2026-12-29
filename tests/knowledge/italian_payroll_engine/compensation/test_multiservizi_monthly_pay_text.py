"""Multiservizi: the monthly pay, the day, the extra months, the allowances.

CCNL of 8 June 2021 (PDF pages) and the renewal of 13 June 2025 of the
cooperative and Confapi employers.  March 2026 is tabellare, contingenza and
EDR of 10.33 by level: level 3 of ANIP 843.55 + 515.42 + 10.33 = 1,369.30.

- Art. 10 (p. 23): the function allowance of the quadri, 25.82 a month.
- Art. 10 (p. 33): the operai of the school and health services at parameter
  115, those of the painting lines in force on 1 June 2001 at 125.
- Art. 19 (p. 42): the day is a 22nd of the month on five days a week and a
  26th on six: 1,303.50 / 22 = 59.25 and / 26 = 50.13.
- Arts. 20-21 (p. 42): twelfths of the year and of July to June; "le frazioni
  di mese non superiori ai 15 giorni non saranno calcolate".
- Art. 24 (pp. 43-44): 3% of the tabellare for the cash, 5% of the
  retribuzione base for the collection, amounts by the hour on the 173 of
  art. 19.
- Arts. 66 and 69 (pp. 76, 80): ONBSI, 0.50 each, halved under 20 hours.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import AbsenceEvent
from italian_payroll_engine.inputs import WeeklyHours
from italian_payroll_engine.results import AccountKind
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    QUADRO,
    event_pay,
    month,
)

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]


@pytest.mark.parametrize(
    ("ccnl", "amounts"),
    [
        (
            ANIP,
            "1237.91 1303.50 1346.40 1369.30 1421.43 1442.86 1529.67 1778.96 1979.27",
        ),
        (
            COOP,
            "1274.61 1343.50 1388.60 1412.60 1467.30 1489.83 1581.04 1842.82 2053.03",
        ),
    ],
    ids=["anip", "cooperative"],
)
def test_the_pay_of_each_level(ccnl: str, amounts: str) -> None:
    """Tabellare, contingenza and EDR from level 1 to 7."""
    levels = ("1", "2", "2par115", "3", "4par125", "4", "5", "6", "7")
    found = [
        month(ccnl, level=code, category=IMPIEGATO if code == "7" else OPERAIO)
        for code in levels
    ]

    assert [r.period_gross for r in found] == [Decimal(a) for a in amounts.split()]


@pytest.mark.parametrize(
    ("ccnl", "gross"),
    [(ANIP, "2140.91"), (COOP, "2221.65")],
    ids=["anip", "cooperative"],
)
def test_the_quadri_have_their_allowance(ccnl: str, gross: str) -> None:
    """25.82 on top of 1,572.70 or 1,653.44, 532.06 and 10.33."""
    result = month(ccnl, level="Q", category=QUADRO)
    allowance = [i.amount for i in result.pay_items if "IND_FUNZIONE" in i.item_id]

    assert allowance == [Decimal("25.82")]
    assert result.period_gross == Decimal(gross)


@pytest.mark.parametrize(
    ("ccnl", "days", "deducted"),
    [
        (ANIP, 5, "59.25"),
        (ANIP, 6, "50.13"),
        (COOP, 5, "61.07"),
        (COOP, 6, "51.67"),
    ],
    ids=["anip-five", "anip-six", "cooperative-five", "cooperative-six"],
)
def test_the_day_of_the_month(ccnl: str, days: int, deducted: str) -> None:
    """A day off without pay costs a 22nd or a 26th."""
    away = AbsenceEvent(date(2026, 3, 10), Decimal(8), working_days=1)
    result = month(ccnl, 3, "2", OPERAIO, away, full_time_week_days=days)

    assert event_pay(result) == [Decimal(deducted)]


@pytest.mark.parametrize(
    ("ccnl", "kind", "hired", "amount"),
    [
        (ANIP, "thirteenth", date(2026, 3, 17), "977.63"),
        (ANIP, "thirteenth", date(2026, 3, 16), "1086.25"),
        (ANIP, "fourteenth", date(2026, 3, 17), "325.87"),
        (ANIP, "fourteenth", date(2026, 3, 16), "434.50"),
        (COOP, "thirteenth", date(2026, 3, 17), "1060.13"),
        (COOP, "thirteenth", date(2026, 3, 16), "1177.92"),
        (COOP, "fourteenth", date(2026, 3, 17), "344.62"),
        (COOP, "fourteenth", date(2026, 3, 16), "459.50"),
    ],
    ids=[
        "anip-13th-fifteen-days",
        "anip-13th-sixteen-days",
        "anip-14th-fifteen-days",
        "anip-14th-sixteen-days",
        "cooperative-13th-fifteen-days",
        "cooperative-13th-sixteen-days",
        "cooperative-14th-fifteen-days",
        "cooperative-14th-sixteen-days",
    ],
)
def test_the_twelfths_of_the_extra_months(
    ccnl: str, kind: str, hired: date, amount: str
) -> None:
    """The month of the hire counts from its sixteenth day of service on.

    Hired on 17 March: nine twelfths in December, three at the end of June,
    paid by 15 July; on 16 March one more.  Of 1,303.50, or of 1,413.50 and
    1,378.50, each element rounded: 194.80 + 128.49 + 2.58 = 325.87.
    """
    paid = 12 if kind == "thirteenth" else 6
    result = month(ccnl, paid, kind=kind, hired=hired)

    assert result.period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("role", "anip", "cooperative"),
    [
        ("maneggio_denaro", "23.38", "24.58"),
        ("riscossione", "64.66", "66.66"),
        ("rimozione_scorie", "8.65", "8.65"),
        ("reparti_industriali", "6.23", "6.23"),
        ("zone_radioattive", "20.76", "20.76"),
        ("sottosuolo", "5.19", "5.19"),
    ],
    ids=["cash", "collection", "slag", "industrial", "radiation", "underground"],
)
def test_the_allowances_of_the_duties(role: str, anip: str, cooperative: str) -> None:
    """The worker who has the duty is paid that much more in the month."""
    for ccnl, amount in ((ANIP, anip), (COOP, cooperative)):
        more = month(ccnl, roles=frozenset({role})).period_gross

        assert more - month(ccnl).period_gross == Decimal(amount)


@pytest.mark.parametrize(
    ("hours", "share"), [(20, "0.50"), (19, "0.25")], ids=["twenty", "nineteen"]
)
@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
def test_the_bilateral_body_by_hours(ccnl: str, hours: int, share: str) -> None:
    """The reduced amount is for the part-time under 20 hours a week."""
    result = month(
        ccnl,
        weekly_hours=WeeklyHours(Decimal(hours)),
        full_time_weekly_hours=WeeklyHours(Decimal(40)),
    )
    posted = {
        e.account: e.amount
        for e in result.ledger_entries
        if e.entry_id.startswith("onbsi")
    }

    assert posted == {
        AccountKind.BILATERAL_FUND_EMPLOYER: Decimal(share),
        AccountKind.BILATERAL_FUND_EMPLOYEE: Decimal(share),
    }


def test_the_check_of_2025_gives_no_rise() -> None:
    """Art. 73-bis (p. 84): an actual IPCA below the forecast raises nothing.

    ISTAT, 15 June 2026: 1.9% for 2025, forecast 2.0% on 12 June 2025.
    """
    assert month(ANIP, 7).period_gross == month(ANIP, 6).period_gross
