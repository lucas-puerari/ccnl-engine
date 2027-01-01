"""Direct checks of payable days and weights limiting monthly deductions."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month.limit import services
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.employment.fact.inputs import WorkPattern
from italian_payroll_engine.types import present
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from tests.integration.italian_payroll_engine.absence.month import (
    test_services as month_cases,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_FIRST, _SECOND, _LAST = (date(2026, 7, day) for day in (1, 2, 3))
_EVENT = AbsenceEvent(_FIRST, Decimal(3))


def _rules(terms: HourlyTerms) -> AbsenceRules:
    """Use the absence rule of the reusable monthly terms.

    Returns:
        The configured rule for the method under test.
    """
    assert terms.ccnl is not None
    assert terms.ccnl.work_rules is not None
    found = terms.ccnl.work_rules.absence_rules
    assert found is not None
    return found


@pytest.mark.parametrize(
    ("method", "vertical", "expected"),
    [
        (DailyDivisorMethod.BY_HOURLY, False, (Decimal(4), Decimal(40))),
        (DailyDivisorMethod.BY_26, True, (Decimal("4.5"), Decimal(45))),
        (DailyDivisorMethod.BY_26, False, (None, Decimal(100))),
    ],
)
def test_value_of_one_payable_day(
    method: DailyDivisorMethod,
    *,
    vertical: bool,
    expected: tuple[Decimal | None, Decimal],
) -> None:
    """Compare a four-hour day, the average of six and three, and 2600/26."""
    terms = month_cases._terms(method, part_time=True)
    chain = MonthlyPayChain(Decimal(2600), Decimal(0), ())
    pattern = WorkPattern(tuple(map(Decimal, (6, 0, 3, 0, 0, 0, 0))))
    terms = replace(
        terms,
        chain=chain,
        month_chain=chain,
        vertical=vertical,
        day_share=Decimal(".5"),
        pattern=pattern,
    )
    assert (
        services._day_of(terms, _rules(terms), _EVENT, _FIRST, Decimal(10)) == expected
    )


@pytest.mark.parametrize(
    ("changes", "scheduled", "expected"),
    [
        (False, False, (Decimal(3), Decimal("1.625"), Decimal(1))),
        (False, True, (Decimal(23), Decimal("21.625"), Decimal(1))),
        (True, False, (Decimal("2.333333"), Decimal("1.083333"), Decimal(1))),
    ],
)
def test_hourly_month_limit(
    monkeypatch: pytest.MonkeyPatch,
    *,
    changes: bool,
    scheduled: bool,
    expected: tuple[Decimal, Decimal, Decimal],
) -> None:
    """Earlier day is worth 8/24; its 3 absence hours weigh 2 at the run rate."""
    terms = month_cases._terms(DailyDivisorMethod.BY_HOURLY)
    terms = replace(
        terms,
        schedule_covered=scheduled,
        hours_changes=((_FIRST, Decimal(".5")), (_SECOND, Decimal(1)))
        if changes
        else (),
    )
    rules = _rules(terms)
    selected: list[tuple[date, Decimal, int | None]] = []

    def on_its_days(event: AbsenceEvent) -> HourlyTerms:
        """Give the opening day a lower rate than the following dates.

        Returns:
            The terms selected on the event's date.
        """
        selected.append((event.event_date, event.hours, event.working_days))
        return replace(terms, day_share=Decimal(2 if event.event_date == _FIRST else 3))

    def pay_divided(
        event: AbsenceEvent, own: HourlyTerms, rule: AbsenceRules
    ) -> HourlyBase:
        """Read the selected fixture rate without involving agreement data.

        Returns:
            The hourly base for the test date.
        """
        assert rule is rules
        rate = Decimal(2 if event.event_date == _FIRST else 3)
        assert own.day_share == rate
        return HourlyBase(
            rate, rate * 100, Decimal(100), HourlyBaseMethod.GROSS_INCL_ALLOWANCES, ()
        )

    monkeypatch.setattr(services, "pay_divided", pay_divided)
    found = services.month_limit(
        (_EVENT,),
        (Decimal(6),),
        terms,
        rules,
        (_FIRST, _SECOND, _LAST),
        frozenset({_FIRST, _LAST}),
        widest=_EVENT,
        rate=Decimal(3),
        divided=Decimal(60),
        cap=Decimal(55),
        on_its_days=on_its_days,
    )
    assert (found.month, found.left, found.one) == expected
    assert found.worked == found.left
    assert (found.pay, found.quota, found.hours, found.cap) == (
        Decimal(60),
        Decimal(24),
        Decimal(0),
        Decimal(55),
    )
    assert (found.out, found.per_day) == (0, False)
    if changes:
        assert selected == [
            (_FIRST, Decimal(1), 1),
            (_SECOND, Decimal(1), 1),
            (_LAST, Decimal(1), 1),
            (_FIRST, Decimal(3), None),
        ]
    else:
        assert not selected


@pytest.mark.parametrize(("end", "worked", "one"), [(_FIRST, 2, 1), (_LAST, 0, 2)])
def test_day_limit_uses_the_longest_day_free_of_absences(
    end: date, worked: int, one: int
) -> None:
    """Two half-pay days and one full-pay day are four units of the closing quota."""
    terms = month_cases._terms(DailyDivisorMethod.BY_26)
    full = MonthlyPayChain(Decimal(2600), Decimal(0), ())
    half = replace(full, base=Decimal(1300))
    terms = replace(
        terms,
        chain=full,
        month_chain=half,
        part_time=True,
        day_share=Decimal(".5"),
        hours_changes=((_FIRST, Decimal(1)), (_SECOND, Decimal(".5"))),
    )

    def on_its_days(event: AbsenceEvent) -> HourlyTerms:
        """Identify the chain in force on an individual date.

        Returns:
            Full pay on the first day and half thereafter.
        """
        own = full if event.event_date == _FIRST else half
        return replace(terms, chain=own, month_chain=own, hours_changes=())

    absence = replace(_EVENT, end_date=end)
    found = services.month_limit(
        (absence,),
        (Decimal(30),),
        terms,
        _rules(terms),
        (_FIRST, _SECOND, _LAST),
        frozenset(),
        widest=absence,
        rate=Decimal(10),
        divided=Decimal(200),
        cap=Decimal(150),
        on_its_days=on_its_days,
    )
    assert (found.quota, found.hours) == (Decimal(50), Decimal(30))
    assert (found.month, found.left, found.worked, found.one) == (4, 4, worked, one)


def test_calendar_month_divisor_reads_the_priced_date() -> None:
    """July's 23 workdays give EUR 100 at full time and EUR 50 at half time."""
    terms = month_cases._terms(DailyDivisorMethod.BY_MONTH_HOURS, part_time=True)
    chain = MonthlyPayChain(Decimal(2300), Decimal(0), ())
    own = replace(
        terms,
        chain=chain,
        month_chain=replace(chain, base=Decimal(1150)),
        day_share=Decimal("0.5"),
    )
    dated = replace(own, hours_changes=((_FIRST, Decimal("0.5")),))
    rules = _rules(dated)
    assert services._day_of(dated, rules, _EVENT, _FIRST, Decimal(10)) == (
        None,
        Decimal(50),
    )
    assert services._worth(
        _SECOND, _EVENT, dated, rules, lambda _event: own
    ) == Decimal(50)


@pytest.mark.parametrize(
    ("schedule", "expected"), [(True, (23, "22.625", 0)), (False, (1, "0.625", 22))]
)
def test_single_day_employment_and_full_calendar_schedule(
    *, schedule: bool, expected: tuple[int, str, int]
) -> None:
    """A 3-hour absence uses 3/8 of one day; a full calendar has 23 workdays."""
    terms = month_cases._terms(DailyDivisorMethod.BY_HOURLY)
    ccnl = present(terms.ccnl)
    work = present(ccnl.work_rules)
    rules = _rules(terms).model_copy(update={"part_month_less_hours": True})
    own = replace(
        terms,
        ccnl=ccnl.model_copy(
            update={"work_rules": work.model_copy(update={"absence_rules": rules})}
        ),
        employed=(_SECOND, _SECOND),
        schedule_covered=schedule,
    )
    event = replace(_EVENT, event_date=_SECOND)
    limit = services.month_limit(
        (event,),
        (Decimal(30),),
        own,
        rules,
        (_SECOND,),
        frozenset(),
        widest=event,
        rate=Decimal(10),
        divided=Decimal(1680),
        cap=Decimal(1680),
        on_its_days=lambda _event: own,
    )
    month, left, out = expected
    assert (limit.month, limit.left, limit.worked, limit.out) == (
        month,
        Decimal(left),
        Decimal(left),
        out,
    )


@pytest.mark.parametrize(("week_days", "month"), [(5, "0"), (6, "1.000001")])
def test_month_limit_closes_an_empty_schedule_with_one_quota(
    monkeypatch: pytest.MonkeyPatch, week_days: int, month: str
) -> None:
    """Saturday in a six-day week counts; 1.0000005 rounds up at six places."""
    own = replace(
        month_cases._terms(DailyDivisorMethod.BY_22),
        full_time_week_days=week_days,
        hours_changes=((_FIRST, Decimal(1)),),
    )
    saturday = date(2026, 7, 4)
    event = replace(_EVENT, event_date=saturday)
    monkeypatch.setattr(
        services, "_day_of", Mock(return_value=(None, Decimal(2_000_000)))
    )
    monkeypatch.setattr(services, "_worth", Mock(return_value=Decimal(2_000_001)))
    result = services.month_limit(
        (event,),
        (Decimal(30),),
        own,
        _rules(own),
        (saturday,),
        frozenset({saturday}),
        widest=event,
        rate=Decimal(10),
        divided=Decimal(100),
        cap=Decimal(100),
        on_its_days=lambda _event: own,
    )
    assert (result.month, result.left, result.worked, result.one) == (
        Decimal(month),
        0,
        0,
        1,
    )
