"""ANINSEI CCNL 2024-2027 (testo ufficiale, PDF pages).

Level IV is paid 1,491.38 a month in 2026, level I 1,322.51, II 1,354.06,
III 1,419.45, VII 1,615.67, VIII A 1,693.59 and VIII B 1,785.91.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.events import NoticeIndemnityEvent
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
)
from tests.knowledge.italian_payroll_engine.support import regular_period

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult
    from italian_payroll_engine.events import WorkEvent

pytestmark = pytest.mark.census("scuole-private-laiche-aninsei")

_CCNL = "scuole-private-laiche-aninsei"
_END = date(2026, 11, 30)


def _november(
    level: str,
    hired: date,
    *,
    cause: TerminationCause | None = None,
    events: tuple[WorkEvent, ...] = (),
) -> PeriodResult:
    period = (
        EmploymentPeriod(hired, _END, cause, just_cause=False)
        if cause
        else EmploymentPeriod(hired, None)
    )
    return regular_period(
        month=11,
        employment=Employment(
            ccnl_id=_CCNL,
            level_code=level,
            contract_type=Permanent(),
            employment_period=period,
            seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
            pension_fund=NoPensionFund(),
        ),
        events=events,
    )


@pytest.mark.parametrize(
    ("hired", "salario"),
    [
        (date(1997, 3, 1), "90.00"),
        (date(2006, 1, 1), "65.00"),
        (date(2009, 12, 31), "65.00"),
        (date(2010, 1, 1), "55.00"),
        (date(2011, 12, 31), "55.00"),
        (date(2012, 1, 1), "45.00"),
        (date(2013, 12, 31), "45.00"),
        (date(2014, 1, 1), "35.00"),
        (date(2020, 8, 31), "35.00"),
        (date(2020, 9, 1), "20.00"),
        (date(2023, 1, 1), "20.00"),
        (date(2023, 1, 2), "0"),
    ],
)
def test_the_salario_di_anzianita_of_the_hire(hired: date, salario: str) -> None:
    """Art. 24, pp. 53-54: the printed total of the band from 1 January 2025.

    Without two years of service at 1 January 2025 nothing is due.
    """
    result = _november("IV", hired)

    assert sum(
        (i.amount for i in result.pay_items if "SAL_ANZ" in i.item_id), Decimal(0)
    ) == Decimal(salario)


@pytest.mark.parametrize(
    ("level", "hired", "indemnity"),
    [
        ("I", date(2016, 12, 1), "1470.64"),
        ("II", date(2016, 11, 1), "3009.63"),
        ("III", date(2025, 1, 1), "4613.21"),
        ("VII", date(2025, 1, 1), "5250.93"),
        ("VIII_A", date(2025, 1, 1), "7338.89"),
        ("VIII_B", date(2025, 1, 1), "7738.94"),
    ],
    ids=["I-ten-years", "II-past-ten", "III", "VII", "VIII_A", "VIII_B"],
)
def test_the_notice_not_given_on_dismissal(
    level: str, hired: date, indemnity: str
) -> None:
    """Art. 57, p. 78: months of the pay in force, with the 13th twelfth.

    I (1,322.51 + 35 of salario) x 13/12, one month at ten years of service;
    II (1,354.06 + 35) x 13/12 x 2 a month later; III and VII for three
    months, VIII A and B for four.
    """
    result = _november(
        level,
        hired,
        cause=TerminationCause.DISMISSAL,
        events=(NoticeIndemnityEvent(_END),),
    )

    assert [i.amount for i in result.pay_items if i.item_id.endswith("_evt0")] == [
        Decimal(indemnity)
    ]


def test_the_notice_withheld_on_resignation() -> None:
    """Art. 57, p. 78: the party that leaves owes it too.

    Level I with one month: 1,322.51 x 13/12 = 1,432.72.
    """
    result = _november(
        "I",
        date(2025, 1, 1),
        cause=TerminationCause.RESIGNATION,
        events=(NoticeIndemnityEvent(_END, withheld_from_worker=True),),
    )

    assert [
        i.amount for i in result.pay_items if i.item_id.startswith("notice_worker")
    ] == [Decimal("1432.72")]
