"""The hour of absence: its price, its limit, its notices and what it cites.

Commercio at 1,680 a month: 10.00 an hour (1/168), 64.62 a day (1/26).
"""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest
from pydantic import ValidationError

from italian_payroll_engine.absence.decision.rules import (
    absence_decision,
    left_out_decision,
)
from italian_payroll_engine.absence.hour.services import (
    HOUR_WITHOUT_CLAUSE,
    hour_notices,
)
from italian_payroll_engine.absence.models import (
    AbsentHours,
    DailyDivisorMethod,
    HoursMethod,
)
from italian_payroll_engine.absence.month.models import MonthDeduction
from italian_payroll_engine.absence.part_time.rules import DAY_TAKEN_AS_HORIZONTAL
from italian_payroll_engine.absence.policies import (
    applied_rules,
    resolve_absence,
    stated_rules,
)
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.compensation.element.types import MonthlyPayChain
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.errors import MissingRuleError
from italian_payroll_engine.event.facade import AbsenceEvent
from italian_payroll_engine.inputs import WorkPattern
from italian_payroll_engine.provenance.source.rule.models import ProvenanceStatus
from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

_COMMERCIO = load_ccnl("commercio-confcommercio")
_DAY = date(2026, 4, 8)
_FULL, _HALF = (
    MonthlyPayChain(base=Decimal(pay), seniority=Decimal(0), allowances=())
    for pay in (1680, 840)
)
_FROM_ANALOGY = ProvenanceStatus.DERIVED
_EVEN = tuple(Decimal(h) for h in (4, 4, 4, 4, 4, 0, 0))


def _file(
    method: DailyDivisorMethod = DailyDivisorMethod.BY_26,
    hours: HoursMethod | None = HoursMethod.UP_TO_DAY,
    status: ProvenanceStatus = ProvenanceStatus.VERIFIED,
) -> CCNL:
    """Return Commercio with another absence rule.

    Returns:
        The CCNL, without a clause on the hours for ``hours`` ``None``.
    """
    work = _COMMERCIO.work_rules
    assert work is not None
    assert work.absence_rules is not None
    record = work.absence_rules.provenance
    assert record is not None
    rules = work.absence_rules.model_copy(
        update={
            "daily_divisor_method": method,
            "hours": None
            if hours is None
            else AbsentHours(method=hours, provenance=record),
            "provenance": record.model_copy(update={"status": status}),
        }
    )
    work = work.model_copy(update={"absence_rules": rules})
    return _COMMERCIO.model_copy(update={"work_rules": work})


def _terms(ccnl: CCNL | None = None, **changes: object) -> HourlyTerms:
    values: dict[str, object] = {"ccnl": ccnl or _file()}
    values["chain"] = _FULL
    values.update(changes)
    return HourlyTerms(**values)  # type: ignore[arg-type]


def _part_time(**changes: object) -> HourlyTerms:
    values: dict[str, object] = {
        "part_time": True,
        "month_chain": _HALF,
        "day_share": Decimal("0.5"),
        "full_time_weekly_hours": Decimal(40),
    }
    values.update(changes)
    return _terms(None, **values)


def _off(hours: str = "8", days: int | None = None) -> AbsenceEvent:
    return AbsenceEvent(_DAY, Decimal(hours), working_days=days)


@pytest.mark.parametrize(
    ("method", "hours", "amount"),
    [
        ("by_26", "6", "60.00"),
        ("by_26", "7", "64.62"),
        ("by_26", "8", "64.62"),
        ("by_26", "12", "64.62"),
        ("by_26", "13", "130.00"),
        ("by_25", "8", "67.20"),
        ("by_22", "8", "76.36"),
        ("by_30", "8", "56.00"),
        ("by_hourly", "8", "80.00"),
    ],
)
def test_the_hours_of_a_date_cost_a_day_at_most(
    method: str, hours: str, amount: str
) -> None:
    """10.00 an hour up to 1,680 / 26 = 64.62, / 25, / 22 or / 30.

    Thirteen hours on one date do not tell the days, and a CCNL that deducts by
    the hour has no day.
    """
    quota = resolve_absence(_off(hours), _terms(_file(DailyDivisorMethod(method))))

    assert quota.amount == Decimal(amount)
    assert quota.units == Decimal(hours)
    assert quota.divisor == Decimal(168)
    held = Decimal(amount) != 10 * Decimal(hours)
    assert quota.held_to == (Decimal(1) if held else None)
    paid = quota.hourly_rate * Decimal(hours)
    assert paid.quantize(Decimal("0.01")) == Decimal(amount)


def test_absent_hourly_hours_are_reported_without_a_cash_deduction() -> None:
    """Six absent hours were already omitted from the paid hours."""
    terms = _terms(ruleset="ccnl/fixture")
    decision = left_out_decision(_off("6"), terms)
    assert decision.rule == "ccnl/fixture:parameters.hourly_pay"
    assert decision.inputs == {"hours": Decimal(6)}
    assert decision.amount == Decimal(0)


def test_a_week_of_hours_costs_its_days() -> None:
    """Monday 6 to Sunday 12 April, 60 hours: 6/26 = 387.69 and 5/22 = 381.82."""
    week = AbsenceEvent(date(2026, 4, 6), Decimal(60), end_date=date(2026, 4, 12))

    at_26 = resolve_absence(week, _terms())
    at_22 = resolve_absence(week, _terms(_file(DailyDivisorMethod.BY_22)))
    at_30 = resolve_absence(week, _terms(_file(DailyDivisorMethod.BY_30)))

    assert (at_26.amount, at_26.held_to) == (Decimal("387.69"), Decimal(6))
    assert (at_22.amount, at_22.held_to) == (Decimal("381.82"), Decimal(5))
    assert (at_30.amount, at_30.held_to) == (Decimal("392.00"), Decimal(7))


def test_the_absences_of_a_date_cost_a_day_together() -> None:
    """Six hours and two: 6/8 and 2/8 of 64.62, 48.46 and 16.15."""
    long, short = _off("6"), _off("2")
    terms = _terms(absences=(long, short))

    amounts = [resolve_absence(event, terms).amount for event in (long, short)]

    assert amounts == [Decimal("48.46"), Decimal("16.15")]


def test_a_clause_that_prices_each_hour_has_no_day() -> None:
    """Eight hours at 10.00, whatever the 26th."""
    quota = resolve_absence(_off(), _terms(_file(hours=HoursMethod.EACH_HOUR)))

    assert (quota.amount, quota.held_to) == (Decimal("80.00"), None)


def test_a_reason_whose_clause_prices_each_hour_has_no_day() -> None:
    """A strike of eight hours is 80.00, another absence 64.62."""
    ccnl = _file()
    work = ccnl.work_rules
    assert work is not None
    assert work.absence_rules is not None
    assert work.absence_rules.hours is not None
    hours = work.absence_rules.hours.model_copy(
        update={"each_hour_reasons": ("strike",)}
    )
    rules = work.absence_rules.model_copy(update={"hours": hours})
    work = work.model_copy(update={"absence_rules": rules})
    terms = _terms(ccnl.model_copy(update={"work_rules": work}))

    amounts = [
        resolve_absence(replace(_off(), reason=reason), terms).amount
        for reason in ("strike", "lateness", None)
    ]

    assert amounts == [Decimal("80.00"), Decimal("64.62"), Decimal("64.62")]


def test_the_reasons_by_the_hour_need_a_day_to_leave() -> None:
    """They are exceptions to a rule that stops at the day."""
    ccnl = _file()
    assert ccnl.work_rules is not None
    assert ccnl.work_rules.absence_rules is not None
    record = ccnl.work_rules.absence_rules.provenance
    assert record is not None

    with pytest.raises(ValidationError, match="need the up_to_day method"):
        AbsentHours(
            method=HoursMethod.EACH_HOUR,
            each_hour_reasons=("strike",),
            provenance=record,
        )


@pytest.mark.parametrize("hours", [None, HoursMethod.UP_TO_DAY])
def test_a_day_by_analogy_does_not_hold_the_hours(hours: HoursMethod | None) -> None:
    """The metalmeccanici: 80.00 for eight hours; the day stays refused."""
    terms = _terms(_file(hours=hours, status=_FROM_ANALOGY))

    quota = resolve_absence(_off(), terms)

    assert (quota.amount, quota.held_to) == (Decimal("80.00"), None)
    assert quota.method is DailyDivisorMethod.BY_HOURLY
    with pytest.raises(MissingRuleError, match="absence rule is not verified"):
        resolve_absence(_off(days=1), terms)


@pytest.mark.parametrize(
    ("week", "days", "expected"),
    [("40", None, "8"), ("39", 6, "6.5"), (None, None, "7.7538")],
    ids=["five-days", "six-days", "from-the-divisor"],
)
def test_the_day_of_a_file_by_the_hour(
    week: str | None, days: int | None, expected: str
) -> None:
    """The week over its days; 168 x 12 / 52 / 5 when no week is stated."""
    terms = _terms(
        _file(status=_FROM_ANALOGY),
        full_time_weekly_hours=None if week is None else Decimal(week),
        full_time_week_days=days,
    )

    rules = applied_rules(_off(), terms)

    assert not isinstance(rules, str)
    assert rules.daily_hours is not None
    assert round(rules.daily_hours, 4) == Decimal(expected)


@pytest.mark.parametrize(
    ("changes", "hours", "amount"),
    [
        ({"pattern": WorkPattern(weekday_hours=_EVEN)}, "4", "32.31"),
        ({}, "4", "32.31"),
        ({}, "3", "30.00"),
        ({}, "5", "50.00"),
        ({"vertical": True}, "4", "40.00"),
        ({"full_time_weekly_hours": None}, "5", "32.31"),
        ({"full_time_week_days": 6}, "3.5", "35.00"),
        ({"full_time_week_days": 6}, "3.3", "32.31"),
    ],
    ids=[
        "horizontal",
        "no-pattern",
        "short",
        "over-an-even-day",
        "vertical",
        "no-week",
        "over-a-sixth",
        "a-sixth",
    ],
)
def test_the_hours_of_a_part_timer_stop_at_his_own_day(
    changes: dict[str, object], hours: str, amount: str
) -> None:
    """Half time: 10.00 an hour, up to 840 / 26 = 32.31 on a day of four hours.

    More hours than an even day, 20 / 5 or 20 / 6, are not of a horizontal part
    time: they are not held to its day.
    """
    quota = resolve_absence(_off(hours), _part_time(**changes))

    assert quota.amount == Decimal(amount)


def test_a_stated_pattern_holds_a_long_day_too() -> None:
    """Six hours of a week of 6, 6, 4, 2 and 2: 32.31, as for the day."""
    week = WorkPattern(weekday_hours=tuple(Decimal(h) for h in (6, 6, 4, 2, 2, 0, 0)))

    quota = resolve_absence(_off("6"), _part_time(pattern=week))

    assert quota.amount == Decimal("32.31")


@pytest.mark.parametrize(
    ("run", "day", "paid", "amount"),
    [
        ("0.5", 8, _FULL, "64.62"),
        ("0.5", 20, _HALF, "80.00"),
        ("1", 8, _HALF, "80.00"),
        ("1", 20, _FULL, "64.62"),
    ],
    ids=["was-full-time", "is-half-time", "was-half-time", "is-full-time"],
)
def test_the_day_is_of_the_hours_in_force_on_its_date(
    run: str, day: int, paid: MonthlyPayChain, amount: str
) -> None:
    """The hours change on the 16th: eight hours are a day at full time.

    At half time they are over an even day of four, whatever the run ends on.
    The terms are those of the date, with its pay.
    """
    after = Decimal(run)
    changes = ((date(2026, 4, 1), Decimal("1.5") - after), (date(2026, 4, 16), after))
    terms = _terms(
        None,
        part_time=after < 1,
        month_chain=paid,
        day_share=after,
        full_time_weekly_hours=Decimal(40),
        hours_changes=changes,
    )
    event = AbsenceEvent(date(2026, 4, day), Decimal(8))

    assert resolve_absence(event, terms).amount == Decimal(amount)


def test_four_hours_before_a_change_stop_at_a_half_day() -> None:
    """Half time to the 15th, full time now: 840 / 26 = 32.31, not 40.00."""
    changes = ((date(2026, 4, 1), Decimal("0.5")), (date(2026, 4, 16), Decimal(1)))
    terms = _terms(
        None,
        month_chain=_HALF,
        full_time_weekly_hours=Decimal(40),
        hours_changes=changes,
    )

    assert resolve_absence(_off("4"), terms).amount == Decimal("32.31")


def test_no_clause_on_the_absences_is_a_notice() -> None:
    """The hour is priced and the run says no clause on it was read."""
    (issue,) = hour_notices(_off("2"), _terms(_file(hours=None, status=_FROM_ANALOGY)))

    assert issue.code == HOUR_WITHOUT_CLAUSE
    assert issue.message == (
        "the absence from 2026-04-08 deducts each hour at the hourly quota of the "
        "CCNL, the monthly pay over 168: no clause on the absences was read, and "
        "one could set another quota; the payroll that knows it states "
        "AbsenceEvent.hourly_rate"
    )
    assert issue.capability == "absence"
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert not issue.blocks


def test_a_part_timer_of_no_pattern_is_told_his_day() -> None:
    """The hours held to a horizontal day: the pattern decides."""
    (issue,) = hour_notices(_off("4"), _part_time())

    assert issue.code == DAY_TAKEN_AS_HORIZONTAL
    assert issue.message == (
        "the 4 hours of absence from 2026-04-08 would deduct more than a day off "
        "and are held to the daily quota of a horizontal part time: no work pattern "
        "is stated, and a day of a vertical or mixed one is worth more; state the "
        "hours of each weekday in Employment.work_pattern "
        "(WorkPattern.weekday_hours)"
    )
    assert (issue.fact, issue.capability) == ("work_pattern", "absence")
    assert issue.status is CalculationStatus.PROVISIONAL
    assert not issue.blocks


@pytest.mark.parametrize(
    ("event", "terms"),
    [
        (_off("2"), _terms()),
        (_off("2"), _terms(_file(hours=None))),
        (_off("2"), _terms(_file(status=_FROM_ANALOGY))),
        (_off("8"), _terms()),
        (_off("3"), _part_time()),
        (_off("4", days=1), _part_time()),
        (
            _off("4"),
            _part_time(pattern=WorkPattern(weekday_hours=_EVEN)),
        ),
        (
            _off("2"),
            _terms(
                _file(hours=None, status=_FROM_ANALOGY),
                deduction=MonthDeduction(Decimal(1680), True, Decimal(1680), 0),
            ),
        ),
    ],
    ids=[
        "clause",
        "verified-day",
        "clause-by-analogy",
        "full-time",
        "short",
        "in-days",
        "pattern",
        "whole-month",
    ],
)
def test_no_notice(event: AbsenceEvent, terms: HourlyTerms) -> None:
    """A clause read, a day not reached or stated, a month not divided."""
    assert hour_notices(event, terms) == ()


def test_a_month_partly_deducted_keeps_the_notice() -> None:
    """Only a month without any pay is not divided."""
    terms = _terms(
        _file(hours=None, status=_FROM_ANALOGY),
        deduction=MonthDeduction(Decimal(5), False, Decimal(1680), 3),
    )

    assert len(hour_notices(_off("2"), terms)) == 1


@pytest.mark.parametrize(
    ("ccnl", "days", "path"),
    [
        (_file(), None, "absence_rules.hours"),
        (_file(), 1, "absence_rules"),
        (_file(hours=None), None, "absence_rules"),
        (_file(status=_FROM_ANALOGY), None, "absence_rules.hours"),
        (
            _file(hours=None, status=_FROM_ANALOGY),
            None,
            "time_supplements.hourly_base_method",
        ),
    ],
    ids=["clause", "day", "no-clause", "clause-by-analogy", "base"],
)
def test_the_decision_cites_what_prices_the_hour(
    ccnl: CCNL, days: int | None, path: str
) -> None:
    """The clause on the hours, else the absence rule, else the hourly base."""
    terms = _terms(ccnl)
    quota = resolve_absence(_off("2", days), terms)

    decision = absence_decision(quota, terms, -quota.amount)

    rules = stated_rules(terms)
    assert rules is not None
    assert rules.provenance is not None
    by_base = path.startswith("time")
    expected = terms.base_source if by_base else rules.provenance.location
    assert decision.rule == f"ccnl:work_rules.{path}"
    assert decision.source == expected
    assert decision.source is not None
    assert "held_to_days" not in decision.inputs


def test_the_decision_tells_the_day_it_stopped_at() -> None:
    """Eight hours held to one day."""
    quota = resolve_absence(_off(), _terms())

    decision = absence_decision(quota, _terms(), -quota.amount)

    assert decision.inputs["held_to_days"] == Decimal(1)
    assert decision.inputs["units"] == Decimal(8)


def test_without_a_ccnl_the_decision_cites_no_source() -> None:
    """A quota given without the file names the rule alone."""
    quota = resolve_absence(_off("2"), _terms())

    decision = absence_decision(quota, HourlyTerms(), -quota.amount)

    assert decision.rule == "ccnl:work_rules.absence_rules"
    assert decision.source is None
