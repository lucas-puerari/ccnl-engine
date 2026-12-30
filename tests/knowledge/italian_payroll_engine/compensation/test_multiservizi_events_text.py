"""Multiservizi: events the CCNL pays apart from the month, by hand.

Level 2 full time, from 1 July 2025: ANIP tabellare 779.21, contingenza 513.96
and EDR 10.33, 1,303.50, a working day a 22nd, 59.25; cooperative 819.21 and
1,343.50, a day 61.07.  Text of 8 June 2021 on the pages of the signed one of
31 May 2011 (CNEL 105782), and the ANIP renewal of 13 June 2025 (CNEL 139292):

- renewal p. 25: ninety more days of leave for violence, 70% by the employer;
- art. 8 (p. 19): dismissed in the probation, paid to the 15th or to the end of
  the month; the 7th level within two months and the 6th within one, and who
  resigns, for the service alone;
- art. 29 (p. 46): moved for good, a third of the globale alone, two thirds
  with the family and a fifteenth for each dependant;
- art. 40 (p. 59): a rest day moved, 7% of the hours worked on it;
- art. 34 n. 2 (p. 53): an operaio sent home unwarned, 70% of the tabellare
  for the first day;
- art. 11 (p. 33; renewal p. 10): ill on a fixed term, the job and the pay last
  a third of the contract at most, months of 30 days.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import (
    AbsenceEvent,
    GenderViolenceLeaveEvent,
    HolidayWorkEvent,
    HolidayWorkKind,
    SicknessEpisode,
    TravelAllowanceEvent,
    WorkEvent,
)
from italian_payroll_engine.inputs import (
    EmploymentPeriod,
    FixedTerm,
    TerminationCause,
    WorkerCategory,
)
from italian_payroll_engine.pay_item.facade import TravelAllowanceItem
from tests.knowledge.italian_payroll_engine.multiservizi_cases import (
    ANIP,
    COOP,
    IMPIEGATO,
    OPERAIO,
    event_pay,
    month,
)
from tests.knowledge.italian_payroll_engine.turismo_cases import run

if TYPE_CHECKING:
    from italian_payroll_engine import PeriodResult

pytestmark = [
    pytest.mark.census("multiservizi-anip"),
    pytest.mark.census("multiservizi-cooperative-confapi"),
]

_FIRED, _LEFT = TerminationCause.DISMISSAL, TerminationCause.RESIGNATION


def _items(result: PeriodResult) -> dict[str, Decimal]:
    """Return the items of the first event by the last part of their id.

    Returns:
        The amounts, the item without a part of its own under its kind.
    """
    return {
        i.item_id.rpartition("_evt0")[2].strip("_") or i.kind: i.amount
        for i in result.pay_items
        if "_evt0" in i.item_id
    }


def test_the_days_past_the_ninety_of_inps_are_paid_seventy_percent() -> None:
    """A week of November past the 90 days: 5 x 59.25 = 296.25, 207.38 paid."""
    week = tuple(date(2026, 11, day) for day in range(9, 14))
    event = GenderViolenceLeaveEvent(week, days_taken_before=Decimal(90))
    found = sorted(_items(month(ANIP, 11, "2", OPERAIO, event)).values())

    assert found == [Decimal("207.38"), Decimal("296.25")]


def _probation(
    level: str, category: WorkerCategory, hired: date, day: int, cause: TerminationCause
) -> Decimal:
    """Return the monthly pay of March 2026, the month the probation ends in.

    Returns:
        The base and the allowances of the month, without the ratei.
    """
    period = EmploymentPeriod(
        hired,
        date(2026, 3, day),
        cause,
        probation_until=date(2026, 6, 30),
        just_cause=False,
    )
    result = run(
        "regular",
        3,
        ccnl=ANIP,
        period=period,
        employment={
            "level_code": level,
            "category": category,
            "roles": frozenset(),
            "full_time_week_days": 5,
        },
    )
    monthly = {"base_salary_earning", "fixed_allowance_earning"}
    return sum((i.amount for i in result.pay_items if i.kind in monthly), Decimal(0))


@pytest.mark.parametrize(
    ("day", "cause", "days"),
    [(10, _FIRED, 10), (20, _FIRED, 22), (10, _LEFT, 7), (20, _LEFT, 15)],
    ids=["dismissed-10", "dismissed-20", "resigned-10", "resigned-20"],
)
def test_a_dismissal_in_the_probation_pays_the_half_month(
    day: int, cause: TerminationCause, days: int
) -> None:
    """March has 22 working days, ten to the 15th, 7 to the 10th, 15 to the 20th."""
    paid = _probation("2", OPERAIO, date(2026, 2, 1), day, cause)

    assert abs(paid - Decimal("1303.50") * days / 22) <= Decimal("0.02")


@pytest.mark.parametrize(
    ("level", "hired", "whole"),
    [
        ("7", date(2026, 2, 1), False),
        ("7", date(2026, 1, 1), True),
        ("6", date(2026, 3, 1), False),
        ("6", date(2026, 2, 1), True),
    ],
    ids=["7-second-month", "7-third-month", "6-first-month", "6-second-month"],
)
def test_the_first_months_of_the_upper_levels(
    level: str, hired: date, *, whole: bool
) -> None:
    """Dismissed on 20 March: the service alone within two months, or one."""
    paid = _probation(level, IMPIEGATO, hired, 20, _FIRED)
    full = month(ANIP, 3, level, IMPIEGATO, hired=hired).period_gross

    assert abs(paid - full * (22 if whole else 15) / 22) <= Decimal("0.02")


def _move(dependants: int = 0) -> TravelAllowanceEvent:
    return TravelAllowanceEvent(
        date(2026, 3, 2),
        outside_municipality=True,
        meals_lodging="none",
        days=1,
        relocation=True,
        dependants=dependants,
    )


@pytest.mark.parametrize(
    ("ccnl", "dependants", "amount"),
    [
        (ANIP, 0, "434.50"),
        (ANIP, 3, "1129.70"),
        (COOP, 0, "447.83"),
        (COOP, 3, "1164.37"),
    ],
)
def test_the_indemnity_of_a_transfer(ccnl: str, dependants: int, amount: str) -> None:
    """A third, or 2/3 + 3/15 = 13/15, half of it exempt; none in the TFR."""
    result = month(ccnl, 3, "2", OPERAIO, _move(dependants))
    (item,) = (i for i in result.pay_items if isinstance(i, TravelAllowanceItem))
    (tfr,) = (d for d in result.decisions if d.capability == "tfr")

    assert item.amount == Decimal(amount)
    assert abs(item.exempt_amount - item.amount / 2) <= Decimal("0.01")
    assert tfr.inputs["base"] == month(ccnl).period_gross


@pytest.mark.parametrize(
    ("ccnl", "week", "amount"),
    [(ANIP, 5, "4.11"), (ANIP, 6, "3.48"), (COOP, 5, "4.24"), (COOP, 6, "3.59")],
)
def test_a_rest_day_moved(ccnl: str, week: int, amount: str) -> None:
    """1,293.17 or 1,333.17, a 22nd or a 26th of it, 7%."""
    event = HolidayWorkEvent(
        date(2026, 3, 7),
        hours=Decimal(8),
        kind=HolidayWorkKind.REST_DAY,
        service="riposo_spostato",
    )
    result = month(ccnl, 3, "2", OPERAIO, event, full_time_week_days=week)

    assert event_pay(result) == [Decimal(amount)]


def _sent_home(first: int = 10, last: int = 10) -> AbsenceEvent:
    days = last - first + 1
    return AbsenceEvent(
        date(2026, 3, first),
        Decimal(8 * days),
        end_date=date(2026, 3, last),
        working_days=days,
        no_pay_due=False,
        reason="work_interruption_unannounced",
    )


@pytest.mark.parametrize(
    ("ccnl", "deducted"),
    [(ANIP, "34.46"), (COOP, "35.00")],
    ids=["anip", "cooperative"],
)
def test_the_first_day_sent_home_unwarned(ccnl: str, deducted: str) -> None:
    """59.25 less 779.21 / 22 x 70% = 24.79; 61.07 less 26.07."""
    assert event_pay(month(ccnl, 3, "2", OPERAIO, _sent_home())) == [Decimal(deducted)]


@pytest.mark.parametrize(
    ("category", "event", "why"),
    [
        (IMPIEGATO, _sent_home(), "is for operaio alone"),
        (OPERAIO, _sent_home(last=11), r"covers 1 day\(s\), not the 2"),
    ],
    ids=["impiegato", "two-days"],
)
def test_the_seventy_percent_is_of_the_operai_and_of_a_day(
    category: WorkerCategory, event: WorkEvent, why: str
) -> None:
    """Art. 34 n. 2 says "gli operai" and "per la prima giornata"."""
    with pytest.raises(InvalidInputError, match=why):
        month(ANIP, 3, "2", category, event)


def test_the_hours_of_an_absence_are_deducted_over_173() -> None:
    """Art. 19: three hours late, 1,303.50 / 173 x 3 = 22.60."""
    late = AbsenceEvent(date(2026, 3, 10), Decimal(3), no_pay_due=False)

    assert event_pay(month(ANIP, 3, "2", OPERAIO, late)) == [Decimal("22.60")]


def _ill(ccnl: str, planned: int | None, last: date) -> dict[str, Decimal]:
    """Return what February pays, ill since 1 January on a fixed term.

    Returns:
        The amounts of the illness by their part.
    """
    ill = SicknessEpisode("ill", date(2026, 1, 1), last)
    contract = FixedTerm(planned_months=planned)
    return _items(month(ccnl, 2, "2", OPERAIO, ill, contract_type=contract))


@pytest.mark.parametrize("ccnl", [ANIP, COOP], ids=["anip", "cooperative"])
def test_the_pay_of_a_fixed_term_ends_with_a_third_of_it(ccnl: str) -> None:
    """Four months, 40 days, to 9 February; six months, 60, past February.

    February has 20 working days of the 22 the month is divided by, six to the
    9th: 6/20 of the employer's share of the working days.  The two days the
    month lacks close it: the INPS pays nothing for them, so the employer owes
    them whole, 2/22 of the pay, unless its share has ended.  It is whole for
    the contracts of six and 24 months and for the unstated length.
    """
    end = date(2026, 2, 28)
    short, whole = _ill(ccnl, 4, end), _ill(ccnl, 24, end)

    assert whole["intg"] > 0
    of_days = whole["intg"] - whole["abs"] * 2 / 22
    assert abs(short["intg"] - of_days * 6 / 20) <= Decimal("0.01")
    assert short["abs"] == whole["abs"]
    assert short["inps"] == whole["inps"]
    assert _ill(ccnl, 6, end) == _ill(ccnl, None, end) == whole


@pytest.mark.parametrize(
    ("ccnl", "other"), [(ANIP, "340.65"), (COOP, "351.09")], ids=["anip", "cooperative"]
)
def test_the_job_past_the_third_is_suspended(ccnl: str, other: str) -> None:
    """Art. 51 (p. 67): "il rapporto rimane sospeso", so March owes nothing.

    To day 180, the other reading, the employer would pay what a contract of 24
    months is paid.
    """
    ill = SicknessEpisode("ill", date(2026, 1, 1), date(2026, 3, 31))
    short, long = (
        _items(
            month(
                ccnl,
                3,
                "2",
                OPERAIO,
                ill,
                contract_type=FixedTerm(planned_months=planned),
            )
        )
        for planned in (6, 24)
    )

    assert "intg" not in short
    assert long["intg"] == Decimal(other)


def test_the_length_of_the_contract_is_asked() -> None:
    """From the 11th day of illness, the third of a contract of one month."""
    code = "sickness_contract_length_unknown"
    ill = SicknessEpisode("ill", date(2026, 1, 1), date(2026, 1, 11))
    for planned, asked in ((None, True), (24, False)):
        contract = FixedTerm(planned_months=planned)
        result = month(ANIP, 1, "2", OPERAIO, ill, contract_type=contract)
        assert (code in {i.code for i in result.issues}) is asked
