"""Telecomunicazioni: the special part on the CRM/BPO firms.

Coordinated text of the CCNL of 11 November 2025, PDF pp. 155-156: "Tabella a)
Misura e decorrenze dell'incremento del TEM", five increases from 1 April 2026,
and "Tabella b)" with the minimum each leads to and the sector element.  Levels
by the table of Allegato 9 (p. 203): the 2nd, 3rd and 4th level are B1, B2 and
B3 here, with the prefix CRM in the data.

April 2026: 1,345.28 + 24.28 = 1,369.56 (1st), 1,496.31 + 28.65 = 1,524.96,
1,630.14 + 32.48 = 1,662.62, 1,760.82 + 36.05 = 1,796.87, 1,898.73 + 40.00 =
1,938.73 (5th), 1,962.41 + 41.86 = 2,004.27, 2,207.43 + 48.94 = 2,256.37,
2,419.25 + 54.99 = 2,474.24 with 59.39 (7th) or 98.13 (quadri) on top.
December 2026 adds the second increase, 35.00 at the 5th level: 1,973.73.

DECLARED READING for January to March 2026, without a table: the April minimum
less its increase, 1,898.73 - 50.00 + 40.00 = 1,888.73 at the 5th level.

Steps (p. 104): 23.24 at the 3rd level.  Supplementary hours (p. 132): "una
quota oraria della retribuzione maggiorata del 15%".  Notice on a change of
contractor (p. 136): 15 days from the employer.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest

from italian_payroll_engine import InvalidInputError, PeriodResult
from italian_payroll_engine.events import (
    NoticeIndemnityEvent,
    OvertimeEvent,
    OvertimeKind,
)
from italian_payroll_engine.inputs import (
    Apprentice,
    EmploymentPeriod,
    TerminationCause,
    WeeklyHours,
)
from tests.knowledge.italian_payroll_engine.telecomunicazioni_cases import (
    cents,
    events_pay,
    run_tlc,
)

pytestmark = pytest.mark.census("telecomunicazioni-asstel")

_CRM = {"subsector": "crm_bpo"}


def _pay(result: PeriodResult) -> Decimal:
    names = ("base_salary", "allowance_ERS_SETTORE", "allowance_ERS")
    paid = cents(result, *names, "allowance_IND_FUN")
    return sum((Decimal(a) for a in paid.values()), Decimal(0))


@pytest.mark.parametrize(
    ("level", "january", "april", "december"),
    [
        ("CRM-A1", "1339.44", "1369.56", "1390.64"),
        ("CRM-B1", "1489.42", "1524.96", "1549.84"),
        ("CRM-B2", "1622.26", "1662.62", "1690.87"),
        ("CRM-B3", "1751.79", "1796.87", "1828.42"),
        ("CRM-C1", "1888.73", "1938.73", "1973.73"),
        ("CRM-C2", "1951.94", "2004.27", "2040.90"),
        ("CRM-C3", "2195.30", "2256.37", "2299.12"),
        ("CRM-C4", "2464.96", "2533.63", "2581.70"),
        ("CRM-D1", "2503.70", "2572.37", "2620.44"),
    ],
)
def test_the_table_of_the_special_part(
    level: str, january: str, april: str, december: str
) -> None:
    """Minimum and sector element, with the element of the 7th level and quadri."""
    paid = [_pay(run_tlc(m, level=level, employer=_CRM)) for m in (1, 4, 12)]

    assert paid == [Decimal(january), Decimal(april), Decimal(december)]


@pytest.mark.parametrize(
    ("level", "employer"), [("B1", _CRM), ("CRM-B1", {})], ids=["general", "crm"]
)
def test_a_level_of_the_other_part_is_refused(
    level: str, employer: dict[str, str]
) -> None:
    """B1 is the 3rd level in the general part and the 2nd in the special one."""
    with pytest.raises(InvalidInputError, match="crm_bpo"):
        run_tlc(4, level=level, employer=employer)


def test_an_unstated_activity_is_paid_by_the_general_part_with_a_notice() -> None:
    """The run says that the CRM/BPO firms have another table."""
    result = run_tlc(4)

    assert _pay(result) == Decimal("1988.73")
    assert any("crm_bpo" in str(i) for i in result.issues)


def test_a_step_of_the_third_level() -> None:
    """One two-year step at the 3rd level, 23.24."""
    result = run_tlc(4, level="CRM-B2", employer=_CRM, hired=date(2023, 6, 1))

    assert cents(result, "seniority") == {"seniority": "23.24"}


def test_an_apprentice_bound_for_the_third_level() -> None:
    """Art. 20 c. 12, p. 33: "inizialmente inquadrati al secondo livello"."""
    contract = {"contract_type": Apprentice(months_elapsed=0)}
    result = run_tlc(4, level="CRM-B2", employer=_CRM, employment=contract)

    assert _pay(result) == Decimal("1524.96")


def test_two_supplementary_hours() -> None:
    """1,938.73 over 173 is 11.2065 an hour: two with the 15%, 25.78."""
    event = OvertimeEvent(date(2026, 4, 9), Decimal(2), kind=OvertimeKind.SUPPLEMENTARY)
    hours = {
        "weekly_hours": WeeklyHours(Decimal(20)),
        "full_time_weekly_hours": WeeklyHours(Decimal(40)),
    }
    result = run_tlc(
        4, level="CRM-C1", employer=_CRM, employment=hours, events=(event,)
    )

    assert events_pay(result) == ["25.78"]


@pytest.mark.parametrize(
    ("cause", "paid", "owed"),
    [
        (TerminationCause.DISMISSAL, ["1050.15"], []),
        (TerminationCause.RESIGNATION, [], ["210.03 for 3 unworked days"]),
    ],
    ids=["dismissal", "resignation"],
)
def test_the_notice_on_a_change_of_contractor(
    cause: TerminationCause, paid: list[str], owed: list[str]
) -> None:
    """15 and 3 days of 1,938.73 with its thirteenth share, 2,100.29 over 30.

    The employer pays his; what the worker owes is stated by the run, which asks
    for the pay it may be withheld from.
    """
    day = date(2026, 6, 15)
    period = EmploymentPeriod(date(2015, 1, 1), day, cause, just_cause=False)
    result = run_tlc(
        6,
        level="CRM-C1",
        employer=_CRM,
        employment={"roles": frozenset({"cambio_appalto"})},
        period=period,
        events=(NoticeIndemnityEvent(received_on=day),),
    )

    asked = [str(i) for i in result.issues if i.code == "notice_owed_by_worker"]
    assert events_pay(result) == paid
    assert [o in a for o, a in zip(owed, asked, strict=True)] == [True] * len(owed)


def test_the_step_of_december_2027() -> None:
    """P. 156: 1,983.73 at the 5th level."""
    result = run_tlc(12, year=2027, level="CRM-C1", employer=_CRM)

    assert cents(result, "base_salary") == {"base_salary": "1983.73"}
