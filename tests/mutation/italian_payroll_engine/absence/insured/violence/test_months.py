"""The months a CCNL adds to the leave after the ninety days of the law.

Acconciatura art. 61 bis: two months at 30% of the minimo; Comunicazione artigianato
has one.  A month of leave is a month of pay whatever its working days; a part month is
its days at the daily quota.
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.insured.days.rules import (
    deducted_days,
    month_of_leave,
    part_month_of_leave,
)
from italian_payroll_engine.absence.insured.rules import MonthPay
from italian_payroll_engine.absence.insured.violence.models import GenderViolenceRules
from italian_payroll_engine.absence.insured.violence.rules import (
    clause_pay,
    split_leave,
)
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.agreement.validity.rules import TimeSeries
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.compensation.models import Allowance
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import GenderViolenceLeaveEvent
from italian_payroll_engine.provenance.source.rule.models import RuleProvenance
from italian_payroll_engine.sickness.term.rules import DailyQuota
from tests.unit.italian_payroll_engine.builders import _series

_MISSING = RuleProvenance.model_validate({"status": "missing"})
_MARCH = date(2026, 3, 2)


def _rules(**fields: object) -> GenderViolenceRules:
    values = {"employer_rate": "0.3", "provenance": _MISSING, **fields}
    return GenderViolenceRules.model_validate(values)


def _days(first: date, last: date) -> tuple[date, ...]:
    span = (first + timedelta(days=n) for n in range((last - first).days + 1))
    return tuple(day for day in span if day.weekday() <= 4)


def _by_26() -> MonthPay:
    quota = DailyQuota(DailyDivisorMethod.BY_26, Decimal(26))
    return replace(
        _pay(), chain=MonthlyPayChain(Decimal(2600), Decimal(0), ()), quota=quota
    )


def _pay() -> MonthPay:
    return MonthPay(
        chain=MonthlyPayChain(Decimal(1730), Decimal(173), ()),
        quota=DailyQuota(DailyDivisorMethod.BY_HOURLY, Decimal(173), Decimal(8)),
        extra_months=1,
        employee_rate=Decimal("0.0919"),
        agreed_share=Decimal(100),
        piecework={_MARCH: Decimal(12)},
    )


@pytest.mark.parametrize(
    "fields",
    [{}, {"employer_days": 90, "employer_months": 2}],
    ids=["neither", "both"],
)
def test_the_added_time_has_one_measure(fields: dict[str, int]) -> None:
    """Days or months, not both and not none."""
    with pytest.raises(ValidationError, match="either employer_days or employer_month"):
        _rules(**fields)


@pytest.mark.parametrize(
    ("fields", "words"),
    [({"employer_days": 90}, "90"), ({"employer_months": 1}, "1 months")],
)
def test_the_added_time_in_words(fields: dict[str, int], words: str) -> None:
    """The refusal of a day past it names it."""
    assert _rules(**fields).added == words


@pytest.mark.parametrize(
    ("months", "last"), [(1, date(2026, 4, 1)), (2, date(2026, 5, 1))]
)
def test_the_months_run_from_the_first_added_day(months: int, last: date) -> None:
    """From 2 March: one month ends on 1 April, two on 1 May."""
    rules = _rules(employer_months=months)
    event = GenderViolenceLeaveEvent(
        days=_days(_MARCH, last), days_taken_before=Decimal(90)
    )
    shares = split_leave(event, 90, rules)

    assert {(s.inps, s.employer) for s in shares} == {(Decimal(0), Decimal(1))}

    past = GenderViolenceLeaveEvent(
        days=(*event.days, last + timedelta(days=1)), days_taken_before=Decimal(90)
    )
    with pytest.raises(InvalidInputError, match=f"the {months} months the CCNL adds"):
        split_leave(past, 90, rules)


def test_the_day_across_the_end_of_the_law_is_not_of_the_months() -> None:
    """Half of 2 March is INPS's: the month runs from 3 March to 2 April."""
    event = GenderViolenceLeaveEvent(
        days=_days(_MARCH, date(2026, 4, 2)), days_taken_before=Decimal("89.5")
    )
    shares = split_leave(event, 90, _rules(employer_months=1))

    assert (shares[0].inps, shares[0].employer) == (Decimal("0.5"), Decimal("0.5"))
    assert shares[-1].day == date(2026, 4, 2)


def test_months_begun_in_an_earlier_event_are_refused() -> None:
    """90.5 days taken: the first day of the months is not stated."""
    event = GenderViolenceLeaveEvent(days=(_MARCH,), days_taken_before=Decimal("90.5"))

    with pytest.raises(InvalidInputError, match="in one event") as raised:
        split_leave(event, 90, _rules(employer_months=2))
    assert raised.value.field == "GenderViolenceLeaveEvent.days_taken_before"
    assert split_leave(event, 90, _rules(employer_days=90))[0].employer == Decimal(1)


def test_a_month_of_leave_is_a_month_of_pay() -> None:
    """June 2026: 21 working days and the holiday of 2 June, 168 hours of 173."""
    days = tuple(d for d in _days(date(2026, 6, 1), date(2026, 6, 30)) if d.day != 2)

    assert month_of_leave(_pay(), days) == (Decimal(173), Decimal(1903))
    assert deducted_days(_pay(), days) == (Decimal(168), Decimal(1848))


def test_a_month_of_leave_holds_the_allowances() -> None:
    """1,730 + 173 and an allowance of 86.50: 1,989.50 for the month."""
    monthly = TimeSeries.model_validate(_series("86.50"))
    allowance = Allowance(code="CASSA", description="cassa", monthly=monthly)
    pay = _pay()
    chain = replace(pay.chain, allowances=((allowance, Decimal("86.50")),))
    days = _days(date(2026, 2, 2), date(2026, 2, 27))

    month = month_of_leave(replace(pay, chain=chain), days)
    assert month == (Decimal(173), Decimal("1989.50"))


@pytest.mark.parametrize(("month", "last"), [(2, 28), (3, 31), (7, 31)])
def test_a_whole_month_of_any_length(month: int, last: int) -> None:
    """160, 176 and 184 hours of work are the same monthly pay."""
    days = _days(date(2026, month, 1), date(2026, month, last))

    assert month_of_leave(_pay(), days) == (Decimal(173), Decimal(1903))


@pytest.mark.parametrize(
    ("days", "hours"),
    [
        (_days(date(2026, 6, 3), date(2026, 6, 30)), 160),
        (_days(_MARCH, date(2026, 3, 30)), 168),
        (_days(date(2026, 4, 1), date(2026, 4, 29)), 168),
        ((_MARCH,), 8),
        ((), 0),
    ],
    ids=["the-first-left", "the-31st-left", "the-30th-left", "one-day", "none"],
)
def test_a_part_month_is_its_days(days: tuple[date, ...], hours: int) -> None:
    """One day of work left, the first or the last: days of eight hours at 11.00."""
    assert month_of_leave(_pay(), days) == (Decimal(hours), Decimal(11 * hours))


def test_the_pay_of_a_clause_of_the_minimo() -> None:
    """The increments, the agreed share and the piecework stay out."""
    whole = clause_pay(_pay(), _rules(employer_months=2))
    minimo = clause_pay(_pay(), _rules(employer_months=2, of_minimum=True))

    assert whole == _pay()
    assert (minimo.monthly, minimo.agreed_share) == (Decimal(1730), Decimal(0))
    assert minimo.piecework == {}


@pytest.mark.parametrize(
    ("days", "units"),
    [
        (_days(date(2026, 8, 3), date(2026, 8, 31)), 26),
        (_days(date(2026, 10, 1), date(2026, 10, 31)), 26),
        (_days(date(2026, 6, 1), date(2026, 6, 30)), 26),
        (_days(date(2026, 8, 3), date(2026, 8, 7)), 5),
        (_days(date(2026, 8, 3), date(2026, 8, 10)), 7),
        (_days(date(2026, 8, 7), date(2026, 8, 11)), 4),
        (_days(date(2026, 8, 10), date(2026, 8, 14)), 5),
        ((date(2026, 8, 7), date(2026, 8, 11)), 2),
        ((date(2026, 8, 6), date(2026, 8, 10)), 2),
    ],
    ids=[
        "from-a-monday",
        "to-a-saturday",
        "with-a-holiday",
        "a-week",
        "to-the-monday",
        "from-the-friday",
        "before-a-saturday-holiday",
        "no-monday",
        "no-friday",
    ],
)
def test_a_quota_by_the_26th_holds_the_saturdays_inside(
    days: tuple[date, ...], units: int
) -> None:
    """2,600.00 a month: 100.00 a day, the Saturday between two days of leave too."""
    assert month_of_leave(_by_26(), days) == (Decimal(units), Decimal(units * 100))


def test_a_saturday_named_is_a_working_day() -> None:
    """A week of six days: those left out are worked, the month is not whole."""
    six = tuple(sorted({*_days(date(2026, 8, 3), date(2026, 8, 31)), date(2026, 8, 8)}))

    assert month_of_leave(_by_26(), six) == (Decimal(22), Decimal(2200))


@pytest.mark.parametrize(
    ("others", "own", "units"),
    [
        ((date(2026, 10, 1), date(2026, 10, 9)), (12, 30), 17),
        ((date(2026, 10, 1), date(2026, 10, 2)), (5, 30), 23),
        ((date(2026, 10, 1), date(2026, 10, 10)), (12, 30), 15),
    ],
    ids=["two-saturdays", "none-between-the-two", "a-week-of-six-days"],
)
def test_the_month_the_leave_shares_with_inps(
    others: tuple[date, date], own: tuple[int, int], units: int
) -> None:
    """The Saturdays inside the days of the firm alone, not those of INPS."""
    inps = _days(*others)
    if others[1].day == 10:
        inps = (*inps, others[1])
    firm = _days(*(date(2026, 10, day) for day in own))

    assert part_month_of_leave(_by_26(), firm, others=inps)[0] == units
    assert part_month_of_leave(_by_26(), inps, others=inps)[0] == len(inps)
    whole = part_month_of_leave(_by_26(), (*inps, *firm), others=inps)
    assert whole == (Decimal(len(inps) + units), Decimal(100 * (len(inps) + units)))


def test_the_shared_month_is_never_more_than_a_month() -> None:
    """June 2026, one day of INPS: 21 days and 4 Saturdays of the firm, 26 in all."""
    inps, firm = (date(2026, 6, 1),), _days(date(2026, 6, 2), date(2026, 6, 30))
    july = _days(date(2026, 7, 2), date(2026, 7, 31))

    assert part_month_of_leave(_by_26(), firm, others=inps)[0] == 25
    assert part_month_of_leave(_by_26(), july, others=(date(2026, 7, 1),))[0] == 25


def test_a_quota_by_the_hour_has_no_saturdays_to_add() -> None:
    """October 2026: fifteen days of eight hours, and never more than the 173."""
    inps = _days(date(2026, 10, 1), date(2026, 10, 9))
    firm = _days(date(2026, 10, 12), date(2026, 10, 30))
    whole = _days(date(2026, 7, 2), date(2026, 7, 31))

    hours, _ = part_month_of_leave(_pay(), firm, others=inps)
    month, _ = part_month_of_leave(_pay(), whole, others=(date(2026, 7, 1),))
    assert (hours, month) == (Decimal(120), Decimal(173))


def test_the_tfr_holds_the_piecework_unless_the_ccnl_leaves_it_out() -> None:
    """The pay of the days keeps it in both cases."""
    out = replace(_pay(), piecework_in_tfr=False)

    assert _pay().tfr_piecework == {_MARCH: Decimal(12)}
    assert out.tfr_piecework == {}
    assert out.piecework == {_MARCH: Decimal(12)}
