"""The words and the amounts of the issue and notices on the minimum INPS base."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING, Any

import pytest

from italian_payroll_engine.contribution.minimum_base.notice.services import (
    DAYS_CODE,
    EXTRA_MONTH_CODE,
    ISSUE_CODE,
    minimum_base_issues,
)
from italian_payroll_engine.contribution.minimum_base.results import (
    MinimumBase,
    MinimumBaseReason,
)
from italian_payroll_engine.decision.models import (
    CalculationStatus,
    IssueCause,
)
from italian_payroll_engine.events import AbsenceEvent
from tests.unit.italian_payroll_engine.builders import run_context

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue
    from italian_payroll_engine.period.context.services import RunContext


@pytest.fixture(scope="module")
def march() -> RunContext:
    """Give the ordinary run of a month with nothing paid apart.

    Returns:
        Its context.
    """
    return run_context()


@pytest.fixture(scope="module")
def december() -> RunContext:
    """Give the month the thirteenth of a Metalmeccanico is paid apart.

    Returns:
        The context of its ordinary run.
    """
    return run_context(month=12)


def _minimum(reason: MinimumBaseReason, **fields: Any) -> MinimumBase:  # noqa: ANN401
    fields.setdefault("actual", Decimal(1000))
    fields.setdefault("bound", Decimal(1500))
    return MinimumBase(reason=reason, **fields)


def _one(ctx: RunContext, minimum: MinimumBase) -> CalculationIssue:
    (issue,) = minimum_base_issues(ctx, minimum)
    return issue


def test_an_undetermined_minimum_says_both_counts_and_blocks(
    march: RunContext,
) -> None:
    """The amounts shown are on the actual base, the two counts are given."""
    minimum = _minimum(
        MinimumBaseReason.CATEGORY_UNKNOWN,
        compared=Decimal(900),
        counts=((25, Decimal(1453)), (26, Decimal(1512))),
    )

    issue = _one(march, minimum)

    assert issue.code == ISSUE_CODE
    assert issue.status is CalculationStatus.INCOMPLETE
    assert issue.cause is IssueCause.FACT
    assert issue.blocks is True
    assert issue.fact == "category"
    assert issue.message == (
        "the pay of the month 900 is below the minimum of up to 1500 the month "
        "can have (D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1) and "
        "the minimum cannot be fixed (category_unknown): a category of the "
        "sector has a lower minimum and the worker's is not stated: the base is "
        "1453 on 25 days or 1512 on 26 days; the contributions are "
        "undetermined, the amounts shown are computed on the actual base 1000"
    )


@pytest.mark.parametrize(
    ("reason", "cause", "fact"),
    [
        ("PRESENCE_DAYS_UNKNOWN", "days of presence, not stated", "presence_days"),
        ("PARTIAL_MONTH", "a month begun or ended have two counts", None),
        ("ABSENCE_IN_MONTH", "an absence is paid in part", None),
        ("WEEK_PARTLY_ABSENT", "their share of six", None),
        (
            "WEEK_DAYS_UNKNOWN",
            "(Employment.full_time_week_days)",
            "full_time_week_days",
        ),
        ("MONTH_PAY_UNKNOWN", "the pay of the month is not known", None),
        ("DAYS_PAID_BY_NOBODY", "neither an insurer nor the employer pays", None),
        ("PAID_BY_THE_HOUR", "the days to pay of a worker paid by the hour", None),
        ("PAY_ADDED_TO_MONTH", "adds pay to a month another run paid", None),
        ("MONTHLY_DAYS_UNSOURCED", "no source gives the days of a full month", None),
        ("HOURLY_MINIMUM_UNSOURCED", "INPS publishes no hourly minimum", None),
    ],
)
def test_each_reason_says_its_cause_and_the_fact_it_misses(
    march: RunContext, reason: str, cause: str, fact: str | None
) -> None:
    """Only a fact the request can state is named."""
    issue = _one(march, _minimum(MinimumBaseReason[reason]))

    assert cause in issue.message
    assert issue.fact == fact
    assert issue.cause is (IssueCause.RULE if fact is None else IssueCause.FACT)
    assert "the base is" not in issue.message


def test_contributions_above_the_pay_name_what_each_hourly_rate_takes() -> None:
    """8 hours at 12.50 take 100.00; a leave without a rate is not named."""
    ctx = run_context(
        events=(
            AbsenceEvent(date(2026, 3, 9), Decimal(8), hourly_rate=Decimal("12.50")),
            AbsenceEvent(date(2026, 3, 10), Decimal(4)),
        )
    )
    minimum = _minimum(
        MinimumBaseReason.ABOVE_PAY,
        actual=Decimal(100),
        above_pay=(Decimal(1500), Decimal("137.85")),
    )

    issue = _one(ctx, minimum)

    assert (
        "on the base of 1500 the contributions of the worker are 137.85, more "
        "than the pay 100; AbsenceEvent.hourly_rate 12.50 on 2026-03-09 takes "
        "100.00 for 8 hours; the contributions are undetermined"
    ) in issue.message
    assert "2026-03-10" not in issue.message


@pytest.mark.parametrize(
    ("counted", "words"),
    [({"days": 10}, "10 days"), ({"hours": Decimal(40)}, "40 hours")],
)
def test_a_month_not_paid_in_full_says_what_is_counted(
    march: RunContext, counted: dict[str, Any], words: str
) -> None:
    """Days for a full time, hours for a part time; the base is the larger."""
    minimum = _minimum(
        MinimumBaseReason.ABOVE_MINIMUM,
        actual=Decimal(700),
        minimum=Decimal("581.30"),
        **counted,
    )

    issue = _one(march, minimum)

    assert issue.code == DAYS_CODE
    assert issue.status is CalculationStatus.PROVISIONAL
    assert issue.cause is IssueCause.CONDITION
    assert issue.blocks is False
    assert issue.message.startswith(
        "the month is not paid in full: its minimum INPS base is counted on "
        f"{words} (D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1) and "
        "the base is 700; our reading: six days a week"
    )


@pytest.mark.parametrize(
    ("end_pay", "paid", "reading"),
    [
        (0, "extra month", "whether an extra month paid on its own"),
        (300, "end of the employment", "whether the ratei of the extra months"),
    ],
)
def test_a_run_paid_apart_says_its_base_is_not_raised(
    march: RunContext, end_pay: int, paid: str, reading: str
) -> None:
    """Its own pay is contributed, without a minimum."""
    minimum = _minimum(MinimumBaseReason.EXTRA_MONTH, end_pay=Decimal(end_pay))

    issue = _one(march, minimum)

    assert issue.code == EXTRA_MONTH_CODE
    assert issue.blocks is False
    assert issue.message.startswith(
        f"the INPS base 1000 is the pay of the {paid}, not raised to a minimum"
    )
    assert reading in issue.message


def test_a_raise_in_the_month_of_an_extra_month_may_not_be_due(
    december: RunContext,
) -> None:
    """1,000 raised by 500 to 1,500 with the thirteenth paid apart."""
    minimum = _minimum(MinimumBaseReason.RAISED_TO_MINIMUM, minimum=Decimal(1500))

    issue = _one(december, minimum)

    assert issue.code == EXTRA_MONTH_CODE
    assert issue.message.startswith(
        "the INPS base 1000 is raised by 500 to the minimum 1500 (D.L. 463/1983 "
        "art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1) and an extra month is paid "
        "in the same month; if it counts toward the minimum, all or part of "
        "the raise is not due: "
    )


@pytest.mark.parametrize(
    ("actual", "raised", "own", "other"),
    [
        # 700 of the month below the minimum 1,200: counted, the base is 1,200.
        (1000, 500, 700, 1200),
        # The whole 1,400 passes 1,200: counted, nothing is raised.
        (1400, 100, 1100, 1400),
    ],
)
def test_a_raise_beside_the_pay_of_the_end_gives_the_other_base(
    march: RunContext, actual: int, raised: int, own: int, other: int
) -> None:
    """The minimum of 1,200 has the 300 of the ratei on top: 1,500."""
    minimum = _minimum(
        MinimumBaseReason.RAISED_TO_MINIMUM,
        actual=Decimal(actual),
        minimum=Decimal(1500),
        end_pay=Decimal(300),
    )

    issue = _one(march, minimum)

    assert issue.message.startswith(
        f"the INPS base {own} is raised by {raised} to the minimum 1200 "
        "(D.L. 463/1983 art. 7 c. 1; D.Lgs. 81/2015 art. 11 c. 1) and 300 of "
        "ratei, leave or notice are paid on top of it; if they count toward "
        f"the minimum, the base is {other} instead of 1500: "
    )


@pytest.mark.parametrize("reason", ["RAISED_TO_MINIMUM", "ABOVE_MINIMUM", "APPRENTICE"])
def test_a_full_month_without_pay_apart_has_no_notice(
    march: RunContext, reason: str
) -> None:
    """March has no extra month: a raise needs no second reading."""
    minimum = _minimum(MinimumBaseReason[reason], minimum=Decimal(1500))

    assert minimum_base_issues(march, minimum) == ()


def test_the_days_and_the_extra_month_are_noticed_together(
    december: RunContext,
) -> None:
    """A month begun in December carries both, the days first."""
    minimum = _minimum(
        MinimumBaseReason.RAISED_TO_MINIMUM, minimum=Decimal(1500), days=20
    )

    codes = [i.code for i in minimum_base_issues(december, minimum)]

    assert codes == [DAYS_CODE, EXTRA_MONTH_CODE]


def test_a_sector_without_a_minimum_has_no_issue(march: RunContext) -> None:
    """Domestic work."""
    assert minimum_base_issues(march, None) == ()
