"""Acconciatura: EBNA, SAN.ARTI. and the pay of a firm outside them.

- Accordo interconfederale of 17 December 2021 (pp. 2-3), taken in by the renewal of
  10 October 2022 (p. 2) from 1 October: 11.65 a month for twelve months, whole for a
  part time and an apprentice, or 30.00 a month for thirteen months to the worker.
- Art. 9 bis (2022, p. 3): 10.42 a month to SAN.ARTI., or 25.00 to the worker.
- Art. 9 point 4 (2011, p. 14): the element "incide su tutti gli istituti retributivi
  [...] escluso il TFR", follows the hours of a part time and the share of an
  apprentice.
- INPS takes 10% of the assistance share of EBNA, 3.1359% of it, and of SAN.ARTI.

Level 3 in March 2026, hired in January 2020: 1,472.00 and three increments of 7.75.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine import EmployerProfile, Headcount, PayrollRun
from italian_payroll_engine.events import OvertimeEvent, OvertimeKind
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    FixedTerm,
    WeeklyHours,
    WorkerCategory,
)
from italian_payroll_engine.ledger.models import AccountKind
from tests.knowledge.italian_payroll_engine.employment.builders import (
    amounts,
    commercio_run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.events import WorkEvent
    from italian_payroll_engine.period.results import PeriodResult

pytestmark = pytest.mark.census("acconciatura-estetica-confartigianato")

_ID = "acconciatura-estetica-confartigianato"


def _run(funds: tuple[str, ...], *events: WorkEvent, **worker: Any) -> PeriodResult:  # noqa: ANN401
    firm = EmployerProfile(headcount=Headcount(20), contractual_funds=frozenset(funds))
    fields: dict[str, Any] = {
        "level_code": "3",
        "category": WorkerCategory.OPERAIO,
    } | worker
    return commercio_run(*events, ccnl_id=_ID, employer=firm, **fields)


def _paid(result: PeriodResult) -> Decimal:
    account = AccountKind.BILATERAL_FUND_EMPLOYER
    return sum(
        (e.amount for e in result.ledger_entries if e.account is account), Decimal(0)
    )


@pytest.mark.parametrize(
    ("funds", "paid", "gross"),
    [
        (("ebna", "sanarti"), "22.07", "1495.25"),
        (("ebna",), "11.65", "1520.25"),
        (("sanarti",), "10.42", "1525.25"),
        ((), "0", "1550.25"),
    ],
    ids=["both", "no-sanarti", "no-ebna", "neither"],
)
def test_the_funds_or_the_pay_in_their_place(
    funds: tuple[str, ...], paid: str, gross: str
) -> None:
    """11.65 and 10.42 to the funds, or 30.00 and 25.00 to the worker."""
    result = _run(funds)

    assert abs(_paid(result)) == Decimal(paid)
    assert result.period_gross == Decimal(gross)


def test_the_solidarity_of_the_two_funds() -> None:
    """11.65 x 3.1359% = 0.37 and 10.42 x 10% = 1.04, the employer's."""
    result = _run(("ebna", "sanarti"))

    assert amounts(result, "ebna_2026-03-regular_solidarity") == [Decimal("0.37")]
    assert amounts(result, "sanarti_2026-03-regular_solidarity") == [Decimal("1.04")]


def test_the_thirteenth_of_a_firm_outside() -> None:
    """1,492.00 from October, 23.25 and both elements."""
    result = _run((), run=PayrollRun.thirteenth(2026, 12), month=12)

    assert result.period_gross == Decimal("1570.25")


def test_the_elements_are_not_in_the_tfr() -> None:
    """1,495.25 / 13.5 = 110.76, less 0.50% of the 1,550.25 INPS takes, 7.75."""
    assert amounts(_run(()), "tfr") == [Decimal("103.01")]


def test_the_elements_are_in_the_overtime_hour() -> None:
    """1,550.25 / 173 x 1.25 x 4 = 44.80; without them 43.22."""
    hours = OvertimeEvent(date(2026, 3, 12), Decimal(4), kind=OvertimeKind.WEEKDAY)

    assert amounts(_run((), hours), "2026-03-regular_evt0") == [Decimal("44.80")]
    assert amounts(_run(("ebna", "sanarti"), hours), "2026-03-regular_evt0") == [
        Decimal("43.22")
    ]


@pytest.mark.parametrize(
    ("worker", "elements"),
    [
        (
            {
                "weekly_hours": WeeklyHours(Decimal(20)),
                "full_time_weekly_hours": WeeklyHours(Decimal(40)),
            },
            ["15.00", "12.50"],
        ),
        (
            {
                "contract_type": Apprentice(months_elapsed=2, track="gruppo_1"),
                "employment_period": EmploymentPeriod(date(2026, 1, 1)),
            },
            ["21.00", "17.50"],
        ),
    ],
    ids=["half-time", "apprentice-at-70"],
)
def test_the_elements_of_a_part_time_and_of_an_apprentice(
    worker: dict[str, Any], elements: list[str]
) -> None:
    """Half of 30.00 and 25.00, and 70% of them."""
    result = _run((), **worker)
    found = [
        *amounts(result, "allowance_ebna_element"),
        *amounts(result, "allowance_sanarti_element"),
    ]

    assert found == [Decimal(e) for e in elements]


def test_the_quotas_of_a_part_time_are_whole() -> None:
    """11.65 "dovuta per intero", and the 10.42 no clause reduces."""
    half = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }

    assert abs(_paid(_run(("ebna", "sanarti"), **half))) == Decimal("22.07")


@pytest.mark.parametrize(
    ("ends", "paid"), [(date(2026, 12, 31), "22.07"), (date(2026, 12, 30), "11.65")]
)
def test_the_fixed_terms_of_twelve_months(ends: date, paid: str) -> None:
    """SAN.ARTI. enrols a fixed term of twelve months, not of less."""
    result = _run(
        ("ebna", "sanarti"),
        contract_type=FixedTerm(),
        employment_period=EmploymentPeriod(date(2026, 1, 1), ends),
    )

    assert abs(_paid(result)) == Decimal(paid)
