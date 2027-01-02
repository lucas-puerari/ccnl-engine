"""Telecomunicazioni: the general pay table and what is measured on it.

Coordinated text of the CCNL of 11 November 2025, Allegato 1, PDF p. 154,
"Tabella b) Riepilogo Retribuzione Contrattuale Parte Generale": the minimum
with ex contingenza and EDR from 1 January and 1 December 2026 and from 1 July
2027, and the sector element (ERS).  The 7th level has 59.39 and the quadri
98.13 on top.  January: 1,948.73 + 40.00 = 1,988.73 at the 5th level (C1),
2,487.93 + 54.99 + 59.39 = 2,602.31 at the 7th (C4).  Codes from Allegato 9, p.
203.

Art. 42, p. 106: a thirteenth of the month's pay, "la frazione di mese superiore
a quindici giorni" being a whole month.  Art. 41, p. 104: a step every two years,
25.56 at C1, paid from the month after; the steps of before 28 June 2000 "negli
importi a suo tempo riconosciuti".  Art. 28 cc. 4, 5 and 7, pp. 78-79: 1/26 for a
holiday on a Sunday, 4 November being kept on the first Sunday of the month, and
nothing for one on the substitute rest day.  Art. 15 c. 4, p. 24: who leaves in
the probation is paid "per il solo periodo di servizio prestato".  Art. 51, p.
117: overtime is out of the TFR.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine.events import OvertimeEvent
from italian_payroll_engine.inputs import (
    EarnedIncrements,
    EmploymentPeriod,
    RunKind,
    SeniorityFact,
    SenioritySource,
    TerminationCause,
    Weekday,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")


@pytest.mark.parametrize(
    ("level", "january", "later"),
    [
        ("A1", ["1375.40", "24.28", "0.00", "0.00"], ("1405.52", "1435.64")),
        ("A2", ["1531.85", "28.65", "0.00", "0.00"], ("1567.39", "1602.93")),
        ("B1", ["1670.50", "32.48", "0.00", "0.00"], ("1710.86", "1751.22")),
        ("B2", ["1805.89", "36.05", "0.00", "0.00"], ("1850.97", "1896.05")),
        ("C1", ["1948.73", "40.00", "0.00", "0.00"], ("1998.73", "2048.73")),
        ("C2", ["2014.74", "41.86", "0.00", "0.00"], ("2067.07", "2119.40")),
        ("C3", ["2268.50", "48.94", "0.00", "0.00"], ("2329.57", "2390.64")),
        ("C4", ["2487.93", "54.99", "59.39", "0.00"], ("2556.60", "2625.27")),
        ("D1", ["2487.93", "54.99", "0.00", "98.13"], ("2556.60", "2625.27")),
    ],
)
def test_the_general_table(
    level: str, january: list[str], later: tuple[str, str]
) -> None:
    """Minimum, sector element, element of the 7th level, quadri allowance."""
    names = ("base_salary", "allowance_ERS_SETTORE", "allowance_ERS")
    paid = cents(run_tlc(1, level=level), *names, "allowance_IND_FUN")
    steps = [run_tlc(12, level=level), run_tlc(7, level=level, year=2027)]

    assert [Decimal(a) for a in paid.values()] == [Decimal(a) for a in january]
    assert tuple(cents(s, "base_salary")["base_salary"] for s in steps) == later


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2025, 1, 1), "2038.73"),
        (date(2026, 6, 15), "1189.26"),
        (date(2026, 6, 20), "1019.37"),
    ],
    ids=["whole-year", "sixteen-days-of-june", "eleven-days-of-june"],
)
def test_the_thirteenth(hired: date, paid: str) -> None:
    """2,038.73 in December: whole, 7/12 and 6/12."""
    result = run_tlc(12, kind=RunKind.THIRTEENTH, hired=hired)

    assert result.period_gross == Decimal(paid)


@pytest.mark.parametrize(
    ("hired", "paid"),
    [
        (date(2024, 3, 2), "0.00"),
        (date(2024, 2, 2), "25.56"),
        (date(2009, 1, 1), "178.92"),
    ],
    ids=["two-years-this-month", "two-years-last-month", "seven-steps-at-most"],
)
def test_the_steps_in_march_2026(hired: date, paid: str) -> None:
    """Two years, then the first day of the next month; seven steps at most."""
    result = run_tlc(hired=hired)

    assert cents(result, "seniority") == {"seniority": paid}


def test_the_steps_of_before_june_2000_keep_their_amount() -> None:
    """Seven old steps of 150.00 a month together, and no other step."""
    fact = SeniorityFact(
        months=340,
        as_of=date(2026, 1, 1),
        source=SenioritySource.EMPLOYER_RECORDS,
        earned=EarnedIncrements(count=7, monthly=Decimal("150.00")),
    )
    result = run_tlc(hired=date(1997, 9, 1), employment={"seniority": fact})

    assert Decimal(cents(result, "seniority")["seniority"]) == Decimal(150)


@pytest.mark.parametrize(
    ("month", "rest", "paid"),
    [
        (11, Weekday.SUNDAY, "152.98"),
        (6, Weekday.SUNDAY, "0.00"),
        (6, Weekday.TUESDAY, "0.00"),
    ],
    ids=["1-and-4-november", "2-june", "2-june-on-the-rest-day"],
)
def test_holidays_on_a_rest_day(month: int, rest: Weekday, paid: str) -> None:
    """1 November 2026 is a Sunday, 2 June a Tuesday: two quotas of 76.49, none."""
    result = run_tlc(month, employment={"weekly_rest_day": rest})

    assert cents(result, "sunday_holiday") == {"sunday_holiday": paid}


def test_the_tfr_leaves_overtime_out() -> None:
    """1,988.73 / 13.5 = 147.31 less 0.50% of the pay, and the overtime in neither.

    The contribution of 0.50% (L. 297/1982) is charged on the whole INPS base.
    """
    event = OvertimeEvent(date(2026, 3, 12), Decimal(4))
    plain, extra = run_tlc(), run_tlc(events=(event,))

    assert cents(plain, "tfr") == {"tfr": "137.36"}
    # 58.37 of overtime adds 0.29 of contribution and no accrual.
    assert Decimal(cents(extra, "tfr")["tfr"]) == Decimal("137.07")


def test_who_leaves_in_the_probation_is_paid_the_days_of_service() -> None:
    """2 to 12 March, ten working days of 26: 749.51 and 15.38."""
    period = EmploymentPeriod(
        date(2026, 3, 2),
        date(2026, 3, 12),
        TerminationCause.DISMISSAL,
        just_cause=False,
        probation_until=date(2026, 6, 1),
    )
    paid = cents(run_tlc(period=period), "base_salary", "allowance_ERS_SETTORE")

    assert list(paid.values()) == ["749.51", "15.38"]
