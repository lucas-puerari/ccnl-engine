"""What the household owes at the end of a domestic employment.

CCNL lavoro domestico of 28 October 2025, arts. 17, 39, 40, 41 and 42, on
the "retribuzione globale di fatto" of level BS in 2026 (chiarimento a
verbale 5, art. 2121 c. 3 c.c.): 1253.19 live-in and 937.19 live-in of art.
14 c. 2, with 199.80 of board and lodging; 1291.33 non convivente.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollRun
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.compensation.builders import domestic_month

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

_LIVE_IN = "lavoro-domestico-convivente"
_REDUCED = "lavoro-domestico-convivente-orario-ridotto"
_HOURLY = "lavoro-domestico-non-convivente"


def _items(result: PeriodResult, kind: str) -> list[Decimal]:
    return [i.amount for i in result.pay_items if i.kind == kind]


def _notice(
    ccnl_id: str,
    hired: date,
    cause: TerminationCause = TerminationCause.DISMISSAL,
    weekly_hours: Decimal | None = None,
) -> list[Decimal]:
    ended = date(2026, 3, 10)
    result = domestic_month(
        ccnl_id,
        "BS",
        3,
        NoticeIndemnityEvent(ended),
        weekly_hours=weekly_hours,
        period=EmploymentPeriod(
            hired, ended, cause, False if cause is TerminationCause.DISMISSAL else None
        ),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
    )
    return _items(result, "notice_indemnity_item")


@pytest.mark.parametrize(
    ("ccnl_id", "hired", "amount"),
    [
        (_LIVE_IN, 2025, "678.81"),
        (_REDUCED, 2025, "507.64"),
        (_HOURLY, 2025, "699.47"),
        (_LIVE_IN, 2020, "1494.58"),
        (_REDUCED, 2020, "1111.16"),
        (_HOURLY, 2020, "1566.80"),
    ],
)
def test_the_notice_indemnity_from_25_weekly_hours(
    ccnl_id: str, hired: int, amount: str
) -> None:
    """Art. 40 cc. 1 and 4: 15 days up to five years of service, then 30.

    The month with its tredicesima rateo: 1253.19 x 13 / 12 x 15 / 30 =
    678.81; without the board and lodging it would be 570.59.  Hired in 2020,
    three steps of 42.14: (1253.19 + 126.42) x 13 / 12 = 1494.58.
    """
    assert _notice(ccnl_id, date(hired, 1, 1)) == [Decimal(amount)]


@pytest.mark.parametrize(
    ("ccnl_id", "amount"),
    [(_LIVE_IN, "678.81"), (_REDUCED, "507.64"), (_HOURLY, "699.47")],
)
def test_the_death_of_the_worker_owes_the_notice(ccnl_id: str, amount: str) -> None:
    """Art. 42 c. 1: the indemnity goes to the survivors, as in a dismissal."""
    assert _notice(ccnl_id, date(2025, 1, 1), TerminationCause.DEATH) == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(("hired", "amount"), [(2025, "186.53"), (2023, "363.73")])
@pytest.mark.census("lavoro-domestico-non-convivente")
def test_the_notice_indemnity_below_25_weekly_hours(hired: int, amount: str) -> None:
    """Art. 40 c. 1, 20 hours: 8 days up to two years of service, then 15.

    645.67 x 13 / 12 x 8 / 30 = 186.53; with one step, 51.65 / 2, 671.50 x
    13 / 12 x 15 / 30 = 363.73.
    """
    assert _notice(_HOURLY, date(hired, 1, 1), weekly_hours=Decimal(20)) == [
        Decimal(amount)
    ]


@pytest.mark.parametrize(
    ("ccnl_id", "last_day", "thirteenth", "ferie"),
    [
        (_LIVE_IN, 15, "313.30", ["104.43"]),
        (_REDUCED, 15, "234.30", ["78.10"]),
        (_HOURLY, 15, "322.83", ["107.61"]),
        (_LIVE_IN, 14, "208.87", []),
        (_REDUCED, 14, "156.20", []),
        (_HOURLY, 14, "215.22", []),
    ],
)
def test_a_month_of_fifteen_days_counts_whole(
    ccnl_id: str, last_day: int, thirteenth: str, ferie: list[str]
) -> None:
    """Hired on 1 January, ended in March: chiarimento a verbale 4.

    To the 15th three twelfths of the tredicesima, 1253.19 x 3 / 12 = 313.30,
    and the ferie of March, 26 / 12 = 2.1667 days x 1253.19 / 26 = 104.43;
    to the 14th two twelfths, 208.87, and no ferie of March.  The run opens
    no account of the ferie of the months before.
    """
    result = domestic_month(
        ccnl_id,
        "BS",
        3,
        period=EmploymentPeriod(date(2026, 1, 1), date(2026, 3, last_day)),
        seniority=SeniorityFact(0, date(2026, 1, 1), SenioritySource.PAYSLIP),
    )
    left = [i for i in result.pay_items if i.kind == "leave_settlement_item"]

    assert _items(result, "extra_month_earning") == [Decimal(thirteenth)]
    assert [i.amount for i in left] == [Decimal(f) for f in ferie]
    assert [i.quantity.quantize(Decimal("0.0001")) for i in left] == (
        [Decimal("2.1667")] * len(ferie)
    )


@pytest.mark.parametrize(
    ("ccnl_id", "share"),
    [(_LIVE_IN, "92.83"), (_REDUCED, "69.42"), (_HOURLY, "95.65")],
)
def test_the_tfr_of_a_month_and_of_the_tredicesima(ccnl_id: str, share: str) -> None:
    """Art. 41 c. 1, board and lodging included: 1253.19 / 13.5 = 92.83."""
    month = domestic_month(ccnl_id, "BS", 3)
    thirteenth = domestic_month(ccnl_id, "BS", 12, run=PayrollRun.thirteenth(2026, 12))

    assert _items(month, "tfr_accrual_item") == [Decimal(share)]
    assert _items(thirteenth, "tfr_accrual_item") == [Decimal(share)]
