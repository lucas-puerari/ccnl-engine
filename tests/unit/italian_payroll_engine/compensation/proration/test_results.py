"""The part of the month a run pays, its reason, inputs and issues."""

from __future__ import annotations

from dataclasses import replace
from datetime import date
from decimal import Decimal
from types import SimpleNamespace
from typing import TYPE_CHECKING, cast

import pytest

from italian_payroll_engine.compensation.proration.results import (
    FULL_MONTH,
    RunProration,
)
from italian_payroll_engine.decision.models import (
    CalculationIssue,
    CalculationStatus,
    IssueCause,
)

if TYPE_CHECKING:
    from italian_payroll_engine.compensation.element.types import MonthlyPayChain
    from italian_payroll_engine.compensation.proration.hourly.models import HourlyBasis
    from italian_payroll_engine.compensation.proration.rules import MonthProration

_SPAN = (date(2026, 3, 9), date(2026, 3, 31))
_NOTICE = CalculationIssue(
    code="notice",
    message="a notice",
    status=CalculationStatus.PROVISIONAL,
    cause=IssueCause.RULE,
)


class _Chain:
    """A pay chain that answers with the call it received."""

    allowances: tuple[()] = ()

    @staticmethod
    def scaled(share: Decimal) -> tuple[str, Decimal]:
        """Return the share.

        Returns:
            The call.
        """
        return "scaled", share

    @staticmethod
    def prorated(units: object, divisor: object) -> tuple[str, object, object]:
        """Return the quotas.

        Returns:
            The call.
        """
        return "prorated", units, divisor


_CHAIN = cast("MonthlyPayChain", _Chain())


def _days(*, full: bool = False) -> MonthProration:
    return cast(
        "MonthProration",
        SimpleNamespace(
            full=full,
            units=Decimal(17),
            days=17,
            absent_hours=None,
            divisor=Decimal(26),
            method=SimpleNamespace(value="by_26"),
        ),
    )


def _hours(*, missing: bool = False) -> HourlyBasis:
    return cast(
        "HourlyBasis",
        SimpleNamespace(
            missing=missing,
            reason="hours",
            apply=lambda chain: ("hours", chain),
            inputs=lambda: {"hours": "8"},
            issue=lambda: "hours-issue",
        ),
    )


@pytest.mark.parametrize(
    ("run", "posts", "partial", "missing", "reason", "paid"),
    [
        (FULL_MONTH, True, False, False, None, _CHAIN),
        (
            RunProration(None, posted_by="other"),
            False,
            False,
            False,
            "monthly_pay_posted_by_another_run",
            ("scaled", Decimal(0)),
        ),
        (
            RunProration(None, idle=True),
            False,
            False,
            False,
            "vertical_part_time_month_not_worked",
            ("scaled", Decimal(0)),
        ),
        (
            RunProration(_SPAN),
            True,
            True,
            True,
            "partial_month_rule_missing",
            ("scaled", Decimal(0)),
        ),
        (
            RunProration(_SPAN, _days()),
            True,
            True,
            False,
            "pay_chain_prorated",
            ("prorated", Decimal(17), Decimal(26)),
        ),
        (
            RunProration(_SPAN, _days(full=True)),
            True,
            True,
            False,
            "pay_chain_prorated",
            _CHAIN,
        ),
        (
            RunProration(_SPAN, hourly=_hours()),
            True,
            True,
            False,
            "hours",
            ("hours", _CHAIN),
        ),
        (
            RunProration(None, hourly=_hours(missing=True)),
            True,
            False,
            True,
            "hours",
            ("hours", _CHAIN),
        ),
    ],
    ids=[
        "full",
        "posted",
        "idle",
        "no-rule",
        "prorated",
        "worth-a-month",
        "hourly",
        "hours-missing",
    ],
)
def test_what_a_run_pays_and_why(
    run: RunProration,
    reason: str | None,
    paid: object,
    *,
    posts: bool,
    partial: bool,
    missing: bool,
) -> None:
    """The flags, the reason of the decision and the part of the chain."""
    assert (run.posts_pay, run.partial, run.missing) == (posts, partial, missing)
    assert run.reason == reason
    assert run.apply(_CHAIN) == paid


@pytest.mark.parametrize(
    ("run", "inputs"),
    [
        (FULL_MONTH, {}),
        (RunProration(None, posted_by="other"), {"monthly_pay_posted_by": "other"}),
        (RunProration(None, idle=True), {"month_worked": "false"}),
        (RunProration(_SPAN, hourly=_hours()), {"hours": "8"}),
        (
            RunProration(_SPAN),
            {
                "employed_from": "2026-03-09",
                "employed_until": "2026-03-31",
                "divisor_method": "none",
                "payable_days": "none",
                "divisor": "none",
            },
        ),
        (
            RunProration(_SPAN, _days(), paid_until=date(2026, 4, 2)),
            {
                "paid_until": "2026-04-02",
                "employed_from": "2026-03-09",
                "employed_until": "2026-03-31",
                "divisor_method": "by_26",
                "payable_days": "17",
                "divisor": Decimal(26),
            },
        ),
    ],
    ids=["full", "posted", "idle", "hourly", "no-rule", "prorated"],
)
def test_the_inputs_of_the_decision(
    run: RunProration, inputs: dict[str, object]
) -> None:
    """The facts of the case, none for a full month."""
    assert run.inputs() == inputs


@pytest.mark.parametrize(
    ("run", "issue"),
    [
        (FULL_MONTH, None),
        (RunProration(_SPAN, _days()), None),
        (RunProration(_SPAN, _days(), notice=_NOTICE), _NOTICE),
        (RunProration(None, notice=_NOTICE), _NOTICE),
        (RunProration(_SPAN, hourly=_hours(), notice=_NOTICE), "hours-issue"),
    ],
    ids=["full", "prorated", "notice", "notice-without-span", "hourly"],
)
def test_the_notice_of_a_paid_run(run: RunProration, issue: object) -> None:
    """Nothing is missing: the notice, or what the hours say."""
    assert run.issue() == issue


def test_the_issue_of_a_month_without_a_rule() -> None:
    """The span is named and the pay left undetermined."""
    assert RunProration(_SPAN, notice=_NOTICE).issue() == CalculationIssue(
        code="partial_month_rule_missing",
        capability="base_salary",
        message=(
            "employment covers only 2026-03-09 to 2026-03-31 of the month and "
            "the CCNL data define no daily quota to prorate the monthly pay: the "
            "pay of the month is undetermined, the amounts shown leave it out"
        ),
        status=CalculationStatus.INCOMPLETE,
        cause=IssueCause.RULE,
    )


def test_a_covered_span_pays_the_month_and_says_why() -> None:
    """No scheduled day is missed: the whole chain, with the span stated."""
    run = RunProration(span=_SPAN, schedule_covered=True)
    covered = {
        "employed_from": "2026-03-09",
        "employed_until": "2026-03-31",
        "scheduled_working_days_covered": "true",
    }

    assert run.reason is None
    assert run.apply(_CHAIN) is _CHAIN
    assert run.inputs() == covered

    probation = replace(run, paid_until=date(2026, 4, 15))
    assert probation.inputs() == {"paid_until": "2026-04-15", **covered}
