"""The compulsory paternity leave, paid on the pay of the month before.

Metalmeccanico Federmeccanica C3 impiegato, 2158.26 EUR a month, daily
quota by 26.  Ten working days of leave, 2-6 and 9-13 March 2026; February
paid 2400.00 with 13 monthly payments a year.  By hand (art. 29 and art. 23
D.Lgs. 151/2001): RMGG (2400 + 2400 / 12) / 30 = 86.666667; INPS indemnity
100% * 86.666667 * 10 = 866.67; deduction 2158.26 * 10 / 26 = 830.10.  On
the pay of the run the indemnity would be 779.37.
"""

from __future__ import annotations

from datetime import date

import pytest

from italian_payroll_engine.absence.insured.paternity.handlers import (
    _handle_paternity_leave,
)
from italian_payroll_engine.errors import InvalidInputError
from italian_payroll_engine.events import PaternityLeaveEvent
from tests.unit.italian_payroll_engine.absence.insured.builders import event_context
from tests.unit.italian_payroll_engine.absence.insured.builders import (
    insured_request as _req,
)


def test_paternity_without_daily_quota_cannot_post() -> None:
    """The CCNL quota is needed to deduct paternity pay; its absence blocks posting."""
    effect = _handle_paternity_leave(
        PaternityLeaveEvent((date(2026, 3, 2),)),
        event_context(_req(3), daily_quota=False),
    )
    assert not effect.items
    assert not effect.decisions
    (issue,) = effect.issues
    assert (issue.code, issue.capability, issue.blocks) == (
        "insured_absence_without_daily_quota",
        "paternity_leave",
        True,
    )


@pytest.mark.parametrize(
    ("days", "match"),
    [
        ((), "1 to 25 days"),
        (tuple(date(2026, 3, d) for d in range(1, 27)), "1 to 25 days"),
        ((date(2026, 3, 3), date(2026, 3, 2)), "in order, each day once"),
        ((date(2026, 3, 2), date(2026, 3, 2)), "in order, each day once"),
    ],
)
def test_the_days_are_one_to_twenty_five_in_order(
    days: tuple[date, ...], match: str
) -> None:
    """Art. 27-bis: ten working days, twenty for a multiple birth, and more.

    A CCNL may add a few days at the employer's charge.
    """
    with pytest.raises(InvalidInputError, match=match):
        PaternityLeaveEvent(days)
