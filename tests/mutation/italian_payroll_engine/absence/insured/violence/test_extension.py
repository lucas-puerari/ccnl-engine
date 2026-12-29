"""The days after the statutory 90, across months and at a rate below 1.

Commercio level 4, hired in 2025: 1257.46 + 524.22 = 1781.68 a month.  The
run deducts whole days at 1/26 of each element, together: five days are
5 x 48.3638 = 241.82 and 5 x 20.1623 = 100.81, 342.63; one day 68.52; two
days 96.73 + 40.32 = 137.05.  Four hours at 1781.68 / 168 are 42.42.  The
INPS daily base is 1781.68 x 14 / 12 / 30 = 69.287556.
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine import PayrollEngine
from italian_payroll_engine.catalog.loaders import load_ccnl
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import LeaveHours
from italian_payroll_engine.period.repositories import BundledKnowledgeRepository
from tests.mutation.italian_payroll_engine.absence.insured.violence.test_leave import (
    _WEEK,
    _flat,
    _items,
    _leave,
    _run,
)

if TYPE_CHECKING:
    from italian_payroll_engine.agreement.facade import CCNL

pytestmark = pytest.mark.legal_scenario


class _HalfRate(BundledKnowledgeRepository):
    """Commercio with its 90 added days paid at half the current pay."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        insured = ccnl.work_rules.insured_absence
        assert insured is not None
        assert insured.gender_violence is not None
        violence = insured.gender_violence.model_copy(
            update={"employer_rate": Decimal("0.5")}
        )
        rules = ccnl.work_rules.model_copy(
            update={
                "insured_absence": insured.model_copy(
                    update={"gender_violence": violence}
                )
            }
        )
        return ccnl.model_copy(update={"work_rules": rules})


class _NoCcnlDays(BundledKnowledgeRepository):
    """Commercio without art. 17: the statutory 90 days alone."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        insured = ccnl.work_rules.insured_absence
        assert insured is not None
        rules = ccnl.work_rules.model_copy(
            update={
                "insured_absence": insured.model_copy(update={"gender_violence": None})
            }
        )
        return ccnl.model_copy(update={"work_rules": rules})


@pytest.mark.census("commercio-confcommercio")
def test_the_ccnl_days_at_full_pay_leave_the_month_as_worked() -> None:
    """At 100% of the current pay the employer gives back what it deducts.

    Net pay, the INPS base, the TFR quota and the tax match the plain month;
    only the gross shows the deduction and the pay side by side.
    """
    plain = _run()
    leave = _run(_leave(days=_WEEK, days_taken_before=Decimal(90)))

    assert _items(leave, "absence_deduction") == [Decimal("342.63")]
    assert _items(leave, "absence_integration_item") == [Decimal("342.63")]
    assert _items(leave, "maternity_item") == []
    assert leave.period_net == plain.period_net
    before, after = _flat(plain.closing_state), _flat(leave.closing_state)
    assert {k for k in before if before[k] != after.get(k)} == {"cash.earnings.gross"}


def test_a_lower_employer_rate_pays_its_share_of_the_deduction() -> None:
    """At 50%: 342.63 x 0.5 = 171.315 -> 171.32."""
    result = _run(
        _leave(days=_WEEK, days_taken_before=Decimal(90)),
        engine=PayrollEngine(repository=_HalfRate()),
    )

    assert _items(result, "absence_integration_item") == [Decimal("171.32")]
    assert _items(result, "absence_deduction") == [Decimal("342.63")]


def test_without_ccnl_days_a_day_past_ninety_is_refused() -> None:
    """The statute alone pays 90 days: the 91st has no payer."""
    with pytest.raises(InvalidInputError, match="the 0 the CCNL adds"):
        _run(
            _leave(days=_WEEK[:1], days_taken_before=Decimal(90)),
            engine=PayrollEngine(repository=_NoCcnlDays()),
        )


def test_an_hourly_day_past_ninety_is_the_employers() -> None:
    """Four hours on day 90.5: deducted 42.42 and paid back whole."""
    hours = (LeaveHours(date(2026, 3, 9), Decimal(4)),)
    result = _run(_leave(hours=hours, days_taken_before=Decimal(90)))

    assert _items(result, "absence_deduction") == [Decimal("42.42")]
    assert _items(result, "absence_integration_item") == [Decimal("42.42")]
    assert _items(result, "maternity_item") == []


_ACROSS = _leave(
    days=(date(2026, 3, 30), date(2026, 3, 31), date(2026, 4, 1), date(2026, 4, 2)),
    days_taken_before=Decimal(89),
)


@pytest.mark.parametrize(
    ("month", "inps", "own", "deducted"),
    [
        (3, [Decimal("69.29")], [Decimal("68.52")], [Decimal("137.05")]),
        (4, [], [Decimal("137.05")], [Decimal("137.05")]),
    ],
    ids=["march", "april"],
)
def test_a_leave_across_two_months_counts_the_days_of_the_first(
    month: int, inps: list[Decimal], own: list[Decimal], deducted: list[Decimal]
) -> None:
    """89 days before: 30 March is the 90th, the rest the employer's.

    March pays one INPS day (69.29) and one employer day (68.52); April's
    two days are the employer's, as the count runs over the whole event.
    """
    result = _run(_ACROSS, month=month)

    assert _items(result, "maternity_item") == inps
    assert _items(result, "absence_integration_item") == own
    assert _items(result, "absence_deduction") == deducted


def test_two_leaves_sharing_a_day_are_refused() -> None:
    """A day in two events would be paid twice."""
    first = _leave(days=_WEEK[:2])
    second = _leave(days=_WEEK[1:3], days_taken_before=Decimal(2))
    with pytest.raises(InvalidInputError, match="are in another such event"):
        _run(first, second)


def test_the_same_leave_twice_in_one_run_is_refused() -> None:
    """Two equal copies in one run pay the days twice."""
    leave = _leave(days=_WEEK[:2])
    with pytest.raises(InvalidInputError, match="is stated twice in one run"):
        _run(leave, leave)


def test_split_events_without_common_days_are_accepted() -> None:
    """Two parts of the leave on different days run together."""
    first = _leave(days=_WEEK[:2])
    second = _leave(days=_WEEK[2:4], days_taken_before=Decimal(2))

    assert _items(_run(first, second), "maternity_item") == [
        Decimal("138.58"),
        Decimal("138.58"),
    ]


class _NoHourlyBase(BundledKnowledgeRepository):
    """Commercio without the source of its hourly base."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        work = ccnl.work_rules
        assert work is not None
        assert work.time_supplements is not None
        supplements = work.time_supplements.model_copy(
            update={"hourly_base_provenance": None}
        )
        work = work.model_copy(update={"time_supplements": supplements})
        return ccnl.model_copy(update={"work_rules": work})


class _NoAbsenceRules(BundledKnowledgeRepository):
    """Commercio with no absence rule, so no daily quota."""

    def load_ccnl(self, ccnl_id: str) -> CCNL:
        ccnl = load_ccnl(ccnl_id)
        assert ccnl.work_rules is not None
        rules = ccnl.work_rules.model_copy(update={"absence_rules": None})
        return ccnl.model_copy(update={"work_rules": rules})


def test_hours_without_an_hourly_base_post_only_the_days() -> None:
    """No hourly base: the whole days are paid, the hours raise an issue."""
    hours = (LeaveHours(date(2026, 3, 9), Decimal(4)),)
    result = _run(
        _leave(days=_WEEK, hours=hours),
        engine=PayrollEngine(repository=_NoHourlyBase()),
    )

    assert _items(result, "absence_deduction") == [Decimal("342.63")]
    assert _items(result, "maternity_item") == [Decimal("381.08")]
    (issue,) = (i for i in result.issues if i.capability == "gender_violence_leave")
    assert (issue.code, issue.status) == (
        "gender_violence_hours_underived",
        "incomplete",
    )


def test_employer_hours_without_an_hourly_base_pay_nothing() -> None:
    """Past the 90 days an hourly day without a base is neither deducted nor paid."""
    hours = (LeaveHours(date(2026, 3, 9), Decimal(4)),)
    result = _run(
        _leave(hours=hours, days_taken_before=Decimal(90)),
        engine=PayrollEngine(repository=_NoHourlyBase()),
    )

    assert _items(result, "absence_deduction") == []
    assert _items(result, "absence_integration_item") == []
    assert "gender_violence_hours_underived" in {i.code for i in result.issues}


def test_without_a_daily_quota_the_leave_posts_nothing() -> None:
    """No absence rule: the days cannot be deducted, the run is incomplete."""
    result = _run(
        _leave(days=_WEEK), engine=PayrollEngine(repository=_NoAbsenceRules())
    )

    issue = next(
        i for i in result.issues if i.code == "insured_absence_without_daily_quota"
    )
    assert issue.capability == "gender_violence_leave"
    assert not any(d.capability == "gender_violence_leave" for d in result.decisions)
