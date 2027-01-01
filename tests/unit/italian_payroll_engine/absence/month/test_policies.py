"""Direct checks of month quotas, clipped hours and the six-day notice."""

from __future__ import annotations

import re
from dataclasses import replace
from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING
from unittest.mock import Mock, call, patch

import pytest

from italian_payroll_engine.absence.inputs import AbsenceEvent
from italian_payroll_engine.absence.models import DailyDivisorMethod
from italian_payroll_engine.absence.month import policies
from italian_payroll_engine.absence.month.policies import (
    _in_days,
    day_quota,
    days_out,
    five_day_notice,
    hours_left,
)
from italian_payroll_engine.absence.policies import AbsenceQuota, verified_rules
from italian_payroll_engine.compensation.proration.rules import payable_days
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause
from italian_payroll_engine.working_time.hourly.base.results import HourlyBase
from italian_payroll_engine.working_time.supplement.models import HourlyBaseMethod
from tests.integration.italian_payroll_engine.absence.month import (
    test_services as month_cases,
)

if TYPE_CHECKING:
    from italian_payroll_engine.absence.models import AbsenceRules
    from italian_payroll_engine.working_time.hourly.policies import HourlyTerms

_D = Decimal
_DAY = date(2026, 7, 1)
_BASE = HourlyBase(
    _D(10), _D(2990), _D(299), HourlyBaseMethod.GROSS_INCL_ALLOWANCES, ()
)
_BY26 = DailyDivisorMethod.BY_26
_HOURLY = DailyDivisorMethod.BY_HOURLY


def _rules(terms: HourlyTerms) -> AbsenceRules:
    """Use the absence rule in the shared monthly fixture.

    Returns:
        The configured rule.
    """
    assert terms.ccnl is not None
    assert terms.ccnl.work_rules is not None
    found = terms.ccnl.work_rules.absence_rules
    assert found is not None
    return found


@pytest.mark.parametrize(
    ("method", "expected"), [(_BY26, 115), (DailyDivisorMethod.BY_MONTH_HOURS, 130)]
)
def test_day_quota_uses_the_applicable_divisor(
    method: DailyDivisorMethod, expected: int
) -> None:
    """July's 23 weekdays yield 130 rather than the 26th of 115."""
    assert day_quota(_BASE, _rules(month_cases._terms(method)), _DAY) == _D(expected)


@pytest.mark.parametrize(
    ("mode", "expected"),
    [
        ("hourly", 4),
        ("other-method", 0),
        ("no-span", 0),
        ("no-rule", 0),
        ("no-clause", 0),
    ],
)
def test_only_the_hourly_clause_excludes_outside_days(mode: str, expected: int) -> None:
    """Working days July 1 and 29 through 31 lie outside the employment."""
    terms = month_cases._terms(_HOURLY)
    ccnl = terms.ccnl
    assert ccnl is not None
    assert ccnl.work_rules is not None
    rules = _rules(terms).model_copy(
        update={"part_month_less_hours": mode != "no-clause"}
    )
    work = ccnl.work_rules.model_copy(update={"absence_rules": rules})
    employed = None if mode == "no-span" else (date(2026, 7, 2), date(2026, 7, 28))
    terms = replace(
        terms,
        ccnl=None
        if mode == "no-rule"
        else ccnl.model_copy(update={"work_rules": work}),
        employed=employed,
    )
    with (
        patch.object(policies, "verified_rules", wraps=verified_rules) as verified,
        patch.object(policies, "payable_days", wraps=payable_days) as payable,
    ):
        assert days_out(terms, _BY26 if mode == "other-method" else _HOURLY) == expected
    if mode == "hourly":
        assert employed is not None
        verified.assert_called_once_with(terms, employed[0])
        payable.assert_called_once_with(_HOURLY, *employed)


@pytest.mark.parametrize(("days", "expected"), [(3, "1.75"), (1, "0")])
def test_hours_left_sums_all_hours_and_clamps(days: int, expected: str) -> None:
    """Six plus four absent hours are 1.25 eight-hour days."""
    absences = (AbsenceEvent(_DAY, _D(6)), AbsenceEvent(date(2026, 7, 2), _D(4)))
    assert hours_left(days, iter(absences), _D(8)) == _D(expected)


@pytest.mark.parametrize(
    ("held", "expected"), [(None, 4), (_D(0), 4), (_D("4.5"), 4), (_D(5), 5)]
)
def test_only_an_integral_nonzero_hold_replaces_working_days(
    held: Decimal | None, expected: int
) -> None:
    """Fractional quantities do not assert whole working days."""
    event = AbsenceEvent(
        date(2026, 7, 6), _D(32), end_date=date(2026, 7, 10), working_days=4
    )
    quota = AbsenceQuota(
        _D(400), _D("12.50"), _BY26, _D(26), _D(4), _BASE, held_to=held
    )
    found = _in_days(event, quota)
    assert found.working_days == expected
    assert found.hours == _D(32)
    assert (found is event) is (expected == 4)


@pytest.mark.parametrize("capped", [False, True])
def test_five_day_notice_uses_first_position_and_both_limits(*, capped: bool) -> None:
    """Two weeks take 950 as stated or 1140 with Saturdays before caps."""
    earlier = AbsenceEvent(
        date(2026, 7, 6), _D(40), end_date=date(2026, 7, 10), working_days=5
    )
    later = replace(
        earlier,
        event_date=date(2026, 7, 13),
        end_date=date(2026, 7, 17),
        working_days=None,
    )
    rate = AbsenceQuota(_D(500), _D("12.50"), _BY26, _D(26), _D(5), _BASE)
    derived = {5: earlier, 3: later, 1: earlier}
    quotas = {
        5: rate,
        3: replace(rate, hourly_rate=_D("11.25"), held_to=_D(5)),
        1: replace(rate, method=DailyDivisorMethod.BY_30),
    }
    limit = Mock(
        side_effect=[_D("900.25"), _D("1100.50")] if capped else [_D(1200), _D(1200)]
    )
    notices = five_day_notice(derived, quotas, limit, date(2026, 7, 31))
    assert tuple(notices) == (3,)
    assert limit.call_args_list == [call(0), call(2)]
    issue = notices[3]
    assert (issue.code, issue.fact, issue.capability) == (
        "absence_week_of_five_twenty_sixths",
        None,
        "absence",
    )
    assert (issue.status, issue.cause, issue.blocks) == (
        CalculationStatus.PROVISIONAL,
        IssueCause.CONDITION,
        False,
    )
    expected = (
        ["900.25", "1100.50", "200.25"] if capped else ["950.00", "1140.00", "190.00"]
    )
    assert re.findall(r"\d+\.\d{2}", issue.message) == expected
    assert five_day_notice({5: earlier}, {5: rate}, limit, date(2026, 7, 10)) == {}
