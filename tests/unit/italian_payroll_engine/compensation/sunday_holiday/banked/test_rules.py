"""The holidays on a weekday of rest that UNEBA art. 54 banks.

In 2026: 1 May is a Friday, 25 and 26 December a Friday and a Saturday, 1 and 6
January a Thursday and a Tuesday, 1 November a Sunday.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.calendar.holiday.loaders import load_national_holidays
from italian_payroll_engine.compensation.sunday_holiday.banked.rules import (
    REST_DAY_BANKED,
    banked_day_issue,
)
from italian_payroll_engine.compensation.sunday_holiday.models import SundayHolidayPay
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.employment.rest_day.inputs import Weekday
from italian_payroll_engine.events import HolidayWorkEvent
from italian_payroll_engine.inputs import EmploymentPeriod
from italian_payroll_engine.provenance.source.rule.models import (
    ProvenanceStatus,
    RuleProvenance,
)

if TYPE_CHECKING:
    from italian_payroll_engine.period.context.services import RunContext

_SUNDAY = date(2026, 11, 1)
_LISTED = ("05-01", "11-01", "12-25", "easter_monday", "patron")


def _clause(*, banked: bool = True) -> SundayHolidayPay:
    return SundayHolidayPay(
        holidays=_LISTED,
        rest_day_banked=banked,
        provenance=RuleProvenance(status=ProvenanceStatus.ASSUMED),
    )


def _ctx(
    month: int,
    rest: Weekday,
    patron: str | None = None,
    period: EmploymentPeriod | None = None,
    dates: frozenset[date] | None = None,
    events: tuple[object, ...] = (),
) -> RunContext:
    request = SimpleNamespace(
        period_id=SimpleNamespace(year=2026, month=month),
        weekly_rest_day=rest,
        weekly_rest_days=dates,
        employment_period=period,
        events=events,
        employer=SimpleNamespace(patron_saint_day=patron, options={}),
    )
    parameters = SimpleNamespace(employer_options={})
    return cast(
        "RunContext",
        SimpleNamespace(
            request=request,
            repo=SimpleNamespace(load_national_holidays=load_national_holidays),
            contract=SimpleNamespace(ccnl=SimpleNamespace(parameters=parameters)),
        ),
    )


@pytest.mark.parametrize(
    ("month", "rest", "patron", "listed"),
    [
        (5, Weekday.FRIDAY, None, "2026-05-01"),
        (5, Weekday.FRIDAY, "05-08", "2026-05-01, 2026-05-08"),
        (5, Weekday.FRIDAY, "05-07", "2026-05-01"),
        (4, Weekday.MONDAY, None, "2026-04-06"),
        (5, Weekday.THURSDAY, None, None),
        (6, Weekday.FRIDAY, None, None),
        (12, Weekday.SATURDAY, None, None),
        (11, Weekday.SUNDAY, None, None),
    ],
    ids=[
        "first-of-may",
        "patron-too",
        "patron-on-another-day",
        "easter-monday",
        "another-rest-day",
        "another-month",
        "not-listed",
        "sunday",
    ],
)
def test_the_days_banked(
    month: int, rest: Weekday, patron: str | None, listed: str | None
) -> None:
    """The listed holidays on the rest day, in the month, and no Sunday."""
    issue = banked_day_issue(_ctx(month, rest, patron), _clause(), "sunday")

    assert (issue is None) == (listed is None)
    if issue is not None:
        assert issue.code == REST_DAY_BANKED == "holiday_rest_day_banked"
        assert issue.capability == "sunday"
        assert issue.status is CalculationStatus.PROVISIONAL
        assert issue.cause is IssueCause.CONDITION
        assert issue.blocks is False
        assert issue.message == (
            f"the CCNL banks a paid day of rest for {listed}, a holiday on the "
            "weekly rest day: the run pays nothing for it and does not credit it; "
            "count it in the bank of hours of the worker"
        )


def test_rotating_rest_banks_only_the_listed_rest_date() -> None:
    """May 2026: 1 May Friday banks one day, 8 May alone banks none."""
    first = banked_day_issue(
        _ctx(5, Weekday.SUNDAY, dates=frozenset({date(2026, 5, 1)})),
        _clause(),
        "sunday",
    )
    assert first is not None
    assert "2026-05-01" in first.message
    assert (
        banked_day_issue(
            _ctx(5, Weekday.FRIDAY, dates=frozenset({date(2026, 5, 8)})),
            _clause(),
            "sunday",
        )
        is None
    )
    assert (
        banked_day_issue(
            _ctx(5, Weekday.FRIDAY, dates=frozenset()), _clause(), "sunday"
        )
        is None
    )


def test_a_sunday_of_rest_is_not_banked_too() -> None:
    """1 November 2026 is a Sunday, whose quota the run pays apart."""
    ctx = _ctx(11, Weekday.FRIDAY, dates=frozenset({date(2026, 11, 1)}))

    assert banked_day_issue(ctx, _clause(), "sunday") is None


def test_nothing_without_the_clause_or_the_job() -> None:
    """No clause, one that banks nothing, a worker hired after the day."""
    ctx = _ctx(5, Weekday.FRIDAY)
    later = _ctx(5, Weekday.FRIDAY, period=EmploymentPeriod(date(2026, 5, 4)))

    assert banked_day_issue(ctx, None, "sunday") is None
    assert banked_day_issue(ctx, _clause(banked=False), "sunday") is None
    assert banked_day_issue(later, _clause(), "sunday") is None


@pytest.mark.parametrize(
    ("paid", "events", "banked"),
    [
        ((), (), True),
        (None, (), True),
        (("11-01",), (), False),
        ((), (HolidayWorkEvent(_SUNDAY, unrested_hours=Decimal(8)),), False),
        ((), (HolidayWorkEvent(_SUNDAY, hours=Decimal(8)),), True),
        (
            (),
            (HolidayWorkEvent(date(2026, 11, 2), unrested_hours=Decimal(8)),),
            True,
        ),
        ((), (object(),), True),
    ],
    ids=[
        "banked",
        "no-list",
        "paid-by-law",
        "rest-lost",
        "worked",
        "another-day",
        "another-event",
    ],
)
def test_a_sunday_the_clause_banks(
    paid: tuple[str, ...] | None, events: tuple[object, ...], banked: bool
) -> None:
    """Mobilità art. 29.2.4, 1 November 2026: a rest, but for a day paid or lost."""
    clause = _clause().model_copy(update={"sunday_banked": True, "sunday_paid": paid})
    ctx = _ctx(11, Weekday.SUNDAY, events=events)

    issue = banked_day_issue(ctx, clause, "sunday")

    assert (issue is not None) is banked
