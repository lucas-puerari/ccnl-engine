"""Direct checks of missing income versus zero or unpublished leave rates."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import TYPE_CHECKING

import pytest

from italian_payroll_engine.absence.insured.parental.income.rules import (
    further_days_check,
    income_check,
)
from italian_payroll_engine.absence.insured.parental.inputs import (
    ParentalLeaveEvent,
    ParentalLeaveTaken,
)
from italian_payroll_engine.decision.models import CalculationStatus, IssueCause

if TYPE_CHECKING:
    from italian_payroll_engine.decision.models import CalculationIssue

_FIRST, _LAST = date(2026, 3, 10), date(2026, 3, 11)
_INCOME = (
    "parental_income_unknown",
    "individual_income",
    CalculationStatus.INCOMPLETE,
    True,
)
_PROLONG = (
    "parental_prolongation_unstated",
    "prolonged",
    CalculationStatus.PROVISIONAL,
    False,
)


def _key(issue: CalculationIssue) -> tuple[str, str | None, CalculationStatus, bool]:
    """Check shared metadata and expose the issue-specific fields.

    Returns:
        The stable issue fields relevant to the leave fact.
    """
    assert (issue.capability, issue.cause) == ("parental_leave", IssueCause.FACT)
    return issue.code, issue.fact, issue.status, issue.blocks


@pytest.mark.parametrize(
    ("last_rate", "include_last", "income", "prolonged", "unpublished", "notice"),
    [
        (None, False, None, None, False, None),
        (None, True, None, None, False, _INCOME),
        (None, True, Decimal(0), False, True, None),
        (None, True, Decimal(10000), None, True, _PROLONG),
        (Decimal(0), True, None, None, False, _PROLONG),
        (Decimal(0), True, None, False, False, None),
        (Decimal(0), True, None, True, False, None),
        (Decimal(".30"), True, None, None, False, None),
    ],
)
def test_missing_income_takes_precedence_over_the_prolongation_notice(
    last_rate: Decimal | None,
    *,
    include_last: bool,
    income: Decimal | None,
    prolonged: bool | None,
    unpublished: bool,
    notice: tuple[str, str | None, CalculationStatus, bool] | None,
) -> None:
    """A 0% decision is known; zero income is also a supplied fact."""
    days = (_FIRST, _LAST) if include_last else (_FIRST,)
    rates = {_FIRST: Decimal(".30"), _LAST: last_rate}
    event = ParentalLeaveEvent(
        _FIRST,
        _LAST,
        date(2024, 1, 1),
        ParentalLeaveTaken(own_days=89, enhanced_days=90, shared_days=90),
        individual_income=income,
        prolonged=prolonged,
    )
    issue, missing_table = income_check(rates, iter(days), income, "parental_leave")
    assert missing_table is unpublished
    assert (None if issue is None else _key(issue)) == (
        _INCOME if notice == _INCOME else None
    )
    if issue is not None:
        assert issue.message.startswith(
            "the parental leave runs past the indemnified months: "
            "state the parent's individual_income of the year"
        )
    issues, missing_table = further_days_check(
        event, rates, iter(days), "parental_leave"
    )
    assert missing_table is unpublished
    assert [_key(item) for item in issues] == ([] if notice is None else [notice])
    if notice == _PROLONG and last_rate == Decimal(0):
        assert issues[0].message.startswith(
            "the parental leave runs past the indemnified months and its days "
            "are paid nothing;"
        )
