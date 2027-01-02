"""Legno arredamento: apprentice midpoint, 2026 ipotesi, Sunday holiday, notice.

Apprenticeship rules of 13 December 2016 (PDF p. 35), destination AE4: two
levels below (AE2), one below (AE3), then "retribuzione corrispondente al
valore intermedio" between AE3 and AE4.  September 2026 (ipotesi p. 53: paga
base, contingenza, EDR): AE2 2,065.36, AE3 2,161.48, midpoint 2,209.26.
Ipotesi of 3 September 2026, p. 52: "una tantum [...] € 100,00" in December
2026, a hire of the period counting by the months worked (the month counts
when hired by the 15th); from January 2027 39.00 at AS1: 1,728.95 + 39.00.
CCNL 2010 art. 23 (p. 68): a holiday on a Sunday pays 1/26 of the month,
AS1 2,257.04 / 26 = 86.81.  Notice: operai 7, 14 and 21 "gg. di calendario"
(art. 82, p. 119), intermedi (art. 99, pp. 128-129), impiegati (art. 116,
p. 139).  Arts. 85 (p. 121) and 103 (p. 132): after a passage "l'anzianità di
servizio maturata come operaio sarà computata, agli effetti del preavviso, per il
50%".
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import Employment
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    NoPensionFund,
    Permanent,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    WorkerCategory,
)
from tests.knowledge.italian_payroll_engine.employment.builders import amounts
from tests.knowledge.italian_payroll_engine.support import EMPLOYER, regular_period
from tests.knowledge.italian_payroll_engine.termination.builders import (
    Leaver,
    decision,
    terminate,
)

_LEGNO = "legno-arredamento-federlegno"
_OPERAIO, _IMPIEGATO = WorkerCategory.OPERAIO, WorkerCategory.IMPIEGATO
pytestmark = pytest.mark.census("legno-arredamento-federlegno")


def _employment(
    level: str, contract: Apprentice | Permanent, hired: date
) -> Employment:
    return Employment(
        ccnl_id=_LEGNO,
        level_code=level,
        contract_type=contract,
        employment_period=EmploymentPeriod(hired),
        seniority=SeniorityFact.since(hired, SenioritySource.EMPLOYER_RECORDS),
        pension_fund=NoPensionFund(),
        tfr_treasury_fund=False,
    )


@pytest.mark.parametrize(
    ("months", "gross"),
    [(11, "2065.36"), (12, "2161.48"), (24, "2209.26"), (36, "2257.04")],
    ids=["first-period", "second-period", "midpoint", "qualified"],
)
def test_the_apprentice_of_ae4_by_period(months: int, gross: str) -> None:
    """Base, contingenza and EDR of September 2026; seniority steps apart.

    The firm has a second-level agreement: no guarantee element.
    """
    year, month = divmod(2026 * 12 + 8 - months, 12)
    contract = Apprentice(months, hired_on_unemployment_benefit=False)
    result = regular_period(
        month=9,
        employment=_employment("AE4", contract, date(year, month + 1, 1)),
        employer=replace(EMPLOYER, second_level_premium=True),
    )

    tabular = amounts(result, "base_salary") + amounts(result, "allowance")

    assert sum(tabular, Decimal(0)) == Decimal(gross)


@pytest.mark.parametrize(
    ("year", "month", "base"),
    [(2026, 12, "1728.95"), (2027, 1, "1767.95")],
    ids=["december", "january"],
)
def test_the_39_euro_of_as1(year: int, month: int, base: str) -> None:
    """The paga base of the payslip before and from January 2027."""
    result = regular_period(ccnl_id=_LEGNO, level_code="AS1", year=year, month=month)

    assert amounts(result, "base_salary") == [Decimal(base)]


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2025, 6, 1), "100.00"),
        (date(2026, 4, 10), "62.50"),
        (date(2026, 4, 16), "50.00"),
        (date(2026, 10, 1), "0"),
    ],
    ids=["whole-period", "five-months", "four-months", "after"],
)
def test_the_una_tantum_on_the_december_payslip(hired: date, paid: str) -> None:
    """Eighths of 100.00 for the months from January to August 2026."""
    result = regular_period(month=12, employment=_employment("AS1", Permanent(), hired))
    events = [i.amount for i in result.pay_items if "_evt0" in i.item_id]

    assert sum(events, Decimal(0)) == Decimal(paid)


@pytest.mark.parametrize("month", [10, 11])
def test_the_sunday_holiday_is_a_twenty_sixth(month: int) -> None:
    """4 October and 1 November 2026 are Sundays."""
    result = regular_period(ccnl_id=_LEGNO, level_code="AS1", month=month)
    paid = [i.amount for i in result.pay_items if "sunday_holiday" in i.item_id]

    assert paid == [Decimal("86.81")]


def _resigns(
    level: str, category: WorkerCategory | None, hired: int, former: int | None = 0
) -> Leaver:
    return Leaver(_LEGNO, level, date(hired, 3, 1), category, operaio_months=former)


def _withheld(leaver: Leaver) -> tuple[Decimal | None, str, Decimal]:
    owed = decision(
        terminate(leaver, date(2026, 10, 16), TerminationCause.RESIGNATION),
        "notice_withheld_from_worker",
    )
    return (
        owed.amount,
        str(owed.inputs["unworked_days"]),
        Decimal(str(owed.inputs["indemnity_months"])),
    )


@pytest.mark.parametrize(
    ("level", "days"), [("AE1", "7"), ("AE3", "14"), ("AS1", "21")]
)
def test_the_calendar_days_of_the_operai(level: str, days: str) -> None:
    """Art. 82: the days of a resignation without notice."""
    _, unworked, _ = _withheld(_resigns(level, _OPERAIO, 2025))

    assert unworked == days


@pytest.mark.parametrize(
    ("level", "category", "hired", "months"),
    [
        ("AD1", _IMPIEGATO, 2025, "2"),
        ("AD1", _IMPIEGATO, 2019, "3"),
        ("AC5", _IMPIEGATO, 2012, "4"),
        ("AC4", _IMPIEGATO, 2025, "1.5"),
        ("AS4", _IMPIEGATO, 2019, "2"),
        ("AS2", _IMPIEGATO, 2012, "2.5"),
        ("AE4", _IMPIEGATO, 2025, "1"),
        ("AE3", _IMPIEGATO, 2019, "1.5"),
        ("AE2", _IMPIEGATO, 2012, "2"),
    ],
)
def test_the_months_of_the_impiegati(
    level: str, category: WorkerCategory, hired: int, months: str
) -> None:
    """The three columns of art. 116 up to 5 years, up to 10 and beyond."""
    assert _withheld(_resigns(level, category, hired))[2] == Decimal(months)


@pytest.mark.parametrize(
    ("level", "hired", "months"),
    [
        ("AC2", 2025, "1"),
        ("AC2", 2023, "1.5"),
        ("AC2", 2018, "2"),
        ("AC2", 2008, "2.5"),
        ("AC1", 2023, "1"),
        ("AC1", 2018, "1.5"),
        ("AC1", 2008, "2"),
    ],
)
def test_the_months_of_the_intermedi(level: str, hired: int, months: str) -> None:
    """The two columns of art. 99 by 2, 5 and 15 years."""
    assert _withheld(_resigns(level, None, hired))[2] == Decimal(months)


@pytest.mark.parametrize(
    ("former", "months", "amount"),
    [
        pytest.param(0, "2.5", "6450.41", id="always-impiegato"),
        pytest.param(None, "2.5", "6450.41", id="not-stated"),
        pytest.param(48, "2", "5160.33", id="four-years-operaio"),
    ],
)
def test_half_of_the_service_as_operaio(
    former: int | None, months: str, amount: str
) -> None:
    """Art. 103, AS2 hired in March 2015, 139 months.

    With 48 as operaio 139 - 24 = 115, under ten years.  (2,333.39 + 5 x 9.66)
    x 13 / 12 = 2,580.16 a month: x 2.5 = 6,450.41, x 2 = 5,160.33.  Months not
    stated count as none.
    """
    paid, _, length = _withheld(_resigns("AS2", _IMPIEGATO, 2015, former))

    assert (length, paid) == (Decimal(months), Decimal(amount))
